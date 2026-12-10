export function Brand({ hindi = true }: { hindi?: boolean }) {
  return (
    <span className="brand">
      <span className="brand-wing" aria-hidden="true" />
      <span className="brand-name">VIHANG</span>
      {hindi && <span className="brand-hindi" lang="hi">विहंग</span>}
    </span>
  );
}
