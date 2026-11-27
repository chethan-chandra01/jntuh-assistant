export default function SourceList({ sources }) {
  if (!sources || sources.length === 0) return null;

  return (
    <div className="sources">
      <h4>📚 Sources</h4>
      <ul>
        {sources.map((s, i) => (
          <li key={`${s.source_file}-${s.page}-${i}`}>
            <span className="source-file">📄 {s.source_file}</span>
            {s.page != null && <span className="source-page">Page {s.page}</span>}
          </li>
        ))}
      </ul>
    </div>
  );
}
