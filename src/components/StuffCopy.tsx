import CopyButton from './CopyButton';

/** Fetch the portable edition only when requested; keep the homepage small. */
export default function StuffCopy({ className = '' }: { className?: string }) {
  return <div className={`stuff-copy ${className}`.trim()}>
    <CopyButton
      url="/stuff.txt"
      label="Copy Stuff"
      success="Stuff copied. Paste it into a new ChatGPT or Claude conversation, then add your task."
      className="primary"
    />
  </div>;
}
