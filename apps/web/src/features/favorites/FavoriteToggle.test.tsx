import { act } from 'react';
import { createRoot, type Root } from 'react-dom/client';
import { afterEach, describe, expect, it, vi } from 'vitest';

import { FavoriteToggle } from './FavoriteToggle';

describe('FavoriteToggle 즐겨찾기 토글', () => {
  let root: Root | null = null;
  afterEach(() => { if (root) act(() => root?.unmount()); root = null; });

  it('anonymous, checking, saved 상태의 label과 pressed/disabled를 구분한다', async () => {
    const host = document.createElement('div');
    root = createRoot(host);
    const onToggle = vi.fn();
    await act(async () => root?.render(<FavoriteToggle state={{ phase: 'anonymous', favorite: false }} liveMessage="" onToggle={onToggle} />));
    let button = host.querySelector<HTMLButtonElement>('button');
    expect(button?.ariaLabel).toBe('로그인하고 관심 단지 저장');
    act(() => button?.click());
    expect(onToggle).toHaveBeenCalledTimes(1);

    await act(async () => root?.render(<FavoriteToggle state={{ phase: 'checking', favorite: null }} liveMessage="" onToggle={onToggle} />));
    button = host.querySelector('button');
    expect(button?.ariaLabel).toBe('관심 상태 확인 중');
    expect(button?.disabled).toBe(true);
    expect(button?.getAttribute('aria-busy')).toBe('true');

    await act(async () => root?.render(<FavoriteToggle state={{ phase: 'ready', favorite: true }} liveMessage="관심 단지에 저장했습니다." onToggle={onToggle} />));
    button = host.querySelector('button');
    expect(button?.ariaLabel).toBe('관심 단지 해제');
    expect(button?.getAttribute('aria-pressed')).toBe('true');
    expect(host.querySelector('[aria-live="polite"]')?.textContent).toBe('관심 단지에 저장했습니다.');

    await act(async () => root?.render(<FavoriteToggle state={{ phase: 'error', favorite: null }} liveMessage="" onToggle={onToggle} />));
    expect(host.querySelector<HTMLButtonElement>('button')?.disabled).toBe(true);
  });

});
