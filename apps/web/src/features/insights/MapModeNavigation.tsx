import type { MouseEvent } from 'react';
import { Link } from 'react-router-dom';

import { NewsIcon } from '../../shared/icons';
import { MARKET_NEWS_ENABLED } from '../news/newsFeature';
import { INSIGHT_METRICS, REGION_MODE, type InsightMetric } from './insightMetricConfig';

export function MapModeNavigation({
  activeMetric,
  insightSearch,
  isNewsActive,
  isRegionActive,
  onModeSelect,
}: {
  activeMetric: InsightMetric | null;
  insightSearch: string;
  isNewsActive: boolean;
  isRegionActive: boolean;
  onModeSelect: () => void;
}) {
  const scopeParams = new URLSearchParams(insightSearch);
  const scope = scopeParams.get('scope') === 'NATIONWIDE' ? 'NATIONWIDE' : 'SIDO';
  const regionCode = scopeParams.get('regionCode');

  function handleModeSelect(event: MouseEvent<HTMLAnchorElement>) {
    if (!event.defaultPrevented && event.button === 0
      && !event.metaKey && !event.altKey && !event.ctrlKey && !event.shiftKey) {
      onModeSelect();
    }
  }

  return (
    <nav aria-label="지도 탐색 모드" className="map-mode-navigation">
      <Link aria-current={isRegionActive ? 'page' : undefined} aria-label="지역 탐색" to="/" onClick={handleModeSelect}>
        <REGION_MODE.icon aria-hidden="true" />
        <span>{REGION_MODE.label}</span>
      </Link>
      {INSIGHT_METRICS.map((config) => {
        const params = new URLSearchParams();
        params.set('metric', config.metric);
        params.set('scope', scope);
        if (scope === 'SIDO' && regionCode) {
          params.set('regionCode', regionCode);
        }
        return (
          <Link
            aria-current={activeMetric === config.metric ? 'page' : undefined}
            aria-label={`${config.label} 인사이트`}
            key={config.metric}
            onClick={handleModeSelect}
            to={`/insights?${params.toString()}`}
          >
            <config.icon aria-hidden="true" />
            <span>{config.label}</span>
          </Link>
        );
      })}
      {MARKET_NEWS_ENABLED ? (
        <Link
          aria-current={isNewsActive ? 'page' : undefined}
          aria-label="부동산 뉴스"
          className="map-mode-news-link"
          onClick={handleModeSelect}
          to={`/insights/news?scope=${scope}${scope === 'SIDO' && regionCode ? `&regionCode=${regionCode}` : ''}&category=ALL`}
        >
          <NewsIcon aria-hidden="true" />
          <span>뉴스</span>
        </Link>
      ) : null}
    </nav>
  );
}
