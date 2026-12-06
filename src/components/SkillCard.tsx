import type { CategoryOption, SearchRecord } from '../lib/search';

type Props = { skill: SearchRecord; categories: readonly CategoryOption[]; returnUrl: string };

export default function SkillCard({ skill, returnUrl }: Props) {
  const href = `/skills/${skill.slug}/${returnUrl === '/skills/' ? '' : `?from=${encodeURIComponent(returnUrl)}`}`;
  const preview = skill.summary.length > 140 ? `${skill.summary.slice(0, 137).replace(/\s+\S*$/, '')}…` : skill.summary;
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
        </div>
      </a>
    </li>
  );
}
