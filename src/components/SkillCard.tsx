import type { CategoryOption, SearchRecord } from '../lib/search';

type Props = { skill: SearchRecord; categories: readonly CategoryOption[]; returnUrl: string };

export default function SkillCard({ skill, categories, returnUrl }: Props) {
  const href = `/skills/${skill.slug}/${returnUrl === '/' ? '' : `?from=${encodeURIComponent(returnUrl)}`}`;
  const preview = skill.summary.length > 180 ? `${skill.summary.slice(0, 177).replace(/\s+\S*$/, '')}…` : skill.summary;
  return (
    <li className="skill-card">
      <a className="skill-card-link" href={href}>
        <div className="skill-card-copy">
        <h2 className="skill-card-heading">{skill.title}</h2>
        <p className="skill-card-summary">{preview}</p>
        </div>
        <div className="skill-card-footer">
        <div className="skill-card-meta">
          <span className="skill-card-author">{skill.author.name}</span>
          {skill.sourceOnly && <span className="source-only">Source only</span>}
        </div>
        <div className="skill-card-categories">
          {skill.categories.slice(0, 2).map(id => <span className="skill-category" key={id}>{categories.find(category => category.id === id)?.label ?? id}</span>)}
        </div>
        </div>
      </a>
    </li>
  );
}
