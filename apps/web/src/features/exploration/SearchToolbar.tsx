import type { FormEventHandler, Ref } from 'react';
import { Link } from 'react-router-dom';

import { ChevronDownIcon, SearchIcon } from '../../shared/icons';

export function SearchToolbar({
  expanded,
  panelId,
  hasSelection,
  inputRef,
  toggleRef,
  onToggle,
  onFocus,
  onInputChange,
  onSubmit,
}: {
  expanded: boolean;
  panelId: string;
  hasSelection: boolean;
  inputRef?: Ref<HTMLInputElement>;
  toggleRef?: Ref<HTMLButtonElement>;
  onToggle: () => void;
  onFocus: () => void;
  onInputChange: (value: string) => void;
  onSubmit: FormEventHandler<HTMLFormElement>;
}) {
  return (
    <form aria-label="단지 검색" className="exploration-search-panel" onSubmit={onSubmit}>
      <Link aria-label="홈서치 지도 홈" className="app-brand" to="/">
        <img alt="" aria-hidden="true" className="app-brand-mark" src="/home-search-logo.png?v=3" width="32" height="32" />
      </Link>
      <label className="exploration-search-field">
        <span>단지</span>
        <input
          ref={inputRef}
          aria-label="단지 검색"
          name="q"
          onFocus={onFocus}
          onInput={(event) => onInputChange(event.currentTarget.value)}
          placeholder="단지명 검색"
          type="search"
        />
      </label>
      <button type="submit" aria-label="단지 검색 실행" className="exploration-search-submit"><SearchIcon aria-hidden="true" /></button>
      <button ref={toggleRef} type="button" aria-label={expanded ? '패널 접기' : hasSelection ? '패널 펼치기' : '검색 패널 열기'} aria-expanded={expanded} aria-controls={panelId} className="exploration-toggle" onClick={onToggle}>
        <ChevronDownIcon aria-hidden="true" />
      </button>
    </form>
  );
}
