export function SpellingSuggestion({ term, onSelect }: { term: string; onSelect: (term: string) => void }) {
  return (
    <p className="search-suggestion">
      Did you mean <button type="button" onClick={() => onSelect(term)}>{term}</button>?
    </p>
  );
}
