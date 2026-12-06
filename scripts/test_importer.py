"""Focused importer regression tests. Never fetch or execute catalog content."""
import importlib.util, tempfile, unittest, json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import HTTPError

spec=importlib.util.spec_from_file_location('importer',Path(__file__).with_name('import_catalog.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class ImporterTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.cache=Path(self.temp.name)
        self.patch=patch.object(m,'CACHE',self.cache);self.patch.start()
        m.args=SimpleNamespace(offline=False,refresh=False,date='2026-12-05T00:00:00Z')
        m.snapshot_date=m.args.date
    def tearDown(self): self.patch.stop();self.temp.cleanup()
    def seed(self,url):
        value={'ok':True,'url':url,'checkedAt':'2026-12-05T00:00:00Z','body':'last verified instructions'}
        m.write_json(self.cache/(m.digest(url)+'.json'),value);return value
    def test_fixed_snapshot_is_stable_and_offline(self):
        u='https://skills.marketing/skills';v=self.seed(u);m.args.offline=True
        with patch.object(m,'urlopen',side_effect=AssertionError('offline mode used network')):
            self.assertEqual(m.fetch(u),v);self.assertEqual(m.fetch(u),v)
    def test_transient_failure_keeps_cached_response(self):
        u='https://skills.marketing/skills';v=self.seed(u)
        with patch.object(m,'urlopen',side_effect=HTTPError(u,503,'unavailable',{},None)),patch.object(m.time,'sleep'):
            result=m.fetch(u,True)
        self.assertEqual(result['body'],v['body']);self.assertTrue(result['stale'])
    def test_permanent_unavailability_is_not_reported_available(self):
        u='https://skills.marketing/skills';self.seed(u)
        with patch.object(m,'urlopen',side_effect=HTTPError(u,404,'missing',{},None)):
            result=m.fetch(u,True)
        self.assertFalse(result['ok']);self.assertTrue(result['permanent'])
    def test_listing_failure_preserves_previous_valid_entry(self):
        u='https://skills.marketing/skills/example';old={'id':'stable-id','listingUrls':[u],'instructions':{'availability':'included'}}
        record,account=m.build_record({'url':u,'name':'Marketing','error':'HTTP 503'}, {}, {'stable-id':old})
        self.assertEqual(record,old);self.assertEqual(account['status'],'included-content')
    def test_content_paths_cannot_escape_storage(self):
        for path in ('../secret','/etc/passwd','a/../../b','a\\b','a//b','a/./b'):self.assertFalse(m.safe_path(path),path)
        self.assertTrue(m.safe_path('skills/marketing/SKILL.md'))
    def test_sources_need_observed_https_github_file(self):
        self.assertIsNone(m.source_parts('javascript:alert(1)'))
        self.assertEqual(m.source_parts('https://github.com/a/b/blob/main/skills/x/SKILL.md'),('a','b','main','skills/x/SKILL.md'))
    def test_license_identification_requires_actual_terms(self):
        self.assertIsNone(m.identify_license('MIT'))
        self.assertEqual(m.identify_license('Permission is hereby granted, free of charge. THE SOFTWARE IS PROVIDED "AS IS"'),'MIT')

    def fixture(self):
        listing={'url':'https://skills.marketing/skills/example','name':'Marketing example','categories':['Content'],'sourceUrl':'https://github.com/example/skills/blob/main/skills/example/SKILL.md'}
        repo={'available':True,'url':'https://github.com/example/skills','revision':'revision','license':'MIT','licensePath':'LICENSE','licenseText':'Permission is hereby granted, free of charge. THE SOFTWARE IS PROVIDED "AS IS"','tree':{'tree':[{'type':'blob','path':'skills/example/SKILL.md'}]}}
        return listing,repo
    def test_permanent_source_failure_does_not_retain_available_status(self):
        d,r=self.fixture();old={'id':'existing','listingUrls':[d['url']],'sourceStatus':'available','instructions':{'availability':'included'}}
        with patch.object(m,'fetch',return_value={'ok':False,'error':'HTTP 404','permanent':True}):
            record,account=m.build_record(d,{r['url']:r},{old['id']:old})
        self.assertEqual(record['sourceStatus'],'unavailable');self.assertEqual(record['instructions']['availability'],'source-only')
    def test_repo_transient_failure_keeps_previous_instructions(self):
        d,r=self.fixture();r.update(available=False,error='HTTP 503');old={'id':'existing','listingUrls':[d['url']],'sourceStatus':'available','instructions':{'availability':'included'}}
        with patch.object(m,'fetch',return_value={'ok':True,'body':'# Source'}):
            record,account=m.build_record(d,{r['url']:r},{old['id']:old})
        self.assertEqual(record,old);self.assertIn('refreshWarning',account)
    def test_different_file_license_is_not_silently_whitelisted(self):
        d,r=self.fixture()
        with patch.object(m,'fetch',return_value={'ok':True,'body':'---\nlicense: Apache-2.0\n---\n# Source'}):
            record,account=m.build_record(d,{r['url']:r},{})
        self.assertEqual(record['instructions']['availability'],'source-only');self.assertIn('differs',account['reason'])
    def test_empty_tree_package_inventory_stays_unknown(self):
        d,r=self.fixture();r['tree']['tree']=[]
        with patch.object(m,'fetch',return_value={'ok':False,'error':'HTTP 404','permanent':True}):
            record,_=m.build_record(d,{r['url']:r},{})
        self.assertEqual(record['package']['kind'],'unknown');self.assertIsNone(record['package']['files'])
    def test_missing_ancestor_apache_notice_blocks_redistribution(self):
        d,r=self.fixture();r['license']='Apache-2.0';r['tree']['tree'].append({'type':'blob','path':'skills/NOTICE'})
        def response(url,refresh=False):
            return {'ok':False,'error':'HTTP 503'} if url.endswith('/NOTICE') else {'ok':True,'body':'# Source'}
        with patch.object(m,'fetch',side_effect=response):
            record,_=m.build_record(d,{r['url']:r},{})
        self.assertEqual(record['instructions']['availability'],'source-only');self.assertEqual(record['license']['noticePaths'],[])

if __name__=='__main__': unittest.main()
