/**
 * Crestview Engineering Platform (CEP)
 *
 * RelationshipChartPanel — SLP Audit Table
 *
 * Displays the full SLP closeness relationship chart returned by the
 * "optimized" placement mode.  Collapsible, filterable by rating, with
 * colour-coded badges and shield icons for hard safety override rows.
 *
 * Only rendered when placement_mode === "optimized" and
 * response.relationship_chart is populated.
 */

import React, { useMemo, useState } from 'react';
import type { ClosenessRating, RelationshipEntry } from '../types/siteRecommendation';

// ---------------------------------------------------------------------------
// Rating colour palette
// ---------------------------------------------------------------------------

const RATING_META: Record<
  ClosenessRating,
  { bg: string; text: string; border: string; label: string }
> = {
  A: { bg: '#dcfce7', text: '#15803d', border: '#86efac', label: 'Absolutely Necessary' },
  E: { bg: '#dbeafe', text: '#1d4ed8', border: '#93c5fd', label: 'Especially Important' },
  I: { bg: '#e0f2fe', text: '#0369a1', border: '#7dd3fc', label: 'Important' },
  O: { bg: '#f3f4f6', text: '#6b7280', border: '#d1d5db', label: 'Ordinary' },
  U: { bg: '#fafafa', text: '#9ca3af', border: '#e5e7eb', label: 'Unimportant' },
  X: { bg: '#fee2e2', text: '#dc2626', border: '#fca5a5', label: 'Must Be Apart' },
};

const ALL_RATINGS: ClosenessRating[] = ['A', 'E', 'I', 'O', 'U', 'X'];

// ---------------------------------------------------------------------------
// Sub-components
// ---------------------------------------------------------------------------

function RatingBadge({ rating }: { rating: ClosenessRating }) {
  const meta = RATING_META[rating] ?? RATING_META.U;
  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        minWidth: 28,
        height: 24,
        padding: '0 8px',
        borderRadius: 12,
        fontSize: 12,
        fontWeight: 700,
        letterSpacing: 1,
        backgroundColor: meta.bg,
        color: meta.text,
        border: `1.5px solid ${meta.border}`,
        fontFamily: 'monospace',
      }}
      title={meta.label}
    >
      {rating}
    </span>
  );
}

function SourceBadge({ source }: { source: 'ai' | 'rule' }) {
  const isRule = source === 'rule';
  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 4,
        padding: '2px 8px',
        borderRadius: 10,
        fontSize: 11,
        fontWeight: 600,
        backgroundColor: isRule ? '#fef3c7' : '#ede9fe',
        color: isRule ? '#92400e' : '#5b21b6',
        border: `1px solid ${isRule ? '#fde68a' : '#c4b5fd'}`,
      }}
    >
      {isRule ? (
        <>
          <span aria-label="safety rule" style={{ fontSize: 13 }}>🛡️</span>
          Rule
        </>
      ) : (
        <>
          <span aria-label="ai rated" style={{ fontSize: 13 }}>🤖</span>
          AI
        </>
      )}
    </span>
  );
}

// ---------------------------------------------------------------------------
// Main panel
// ---------------------------------------------------------------------------

interface RelationshipChartPanelProps {
  entries: RelationshipEntry[];
  placementMode: string;
}

export default function RelationshipChartPanel({
  entries,
  placementMode,
}: RelationshipChartPanelProps) {
  const [collapsed, setCollapsed] = useState(true);
  const [filterRating, setFilterRating] = useState<ClosenessRating | 'all'>('all');
  const [search, setSearch] = useState('');

  if (placementMode !== 'optimized' || !entries || entries.length === 0) {
    return null;
  }

  // Filtered entries
  // eslint-disable-next-line react-hooks/rules-of-hooks
  const filtered = useMemo(() => {
    return entries.filter((e) => {
      if (filterRating !== 'all' && e.rating !== filterRating) return false;
      if (search) {
        const q = search.toLowerCase();
        if (
          !e.category_a.toLowerCase().includes(q) &&
          !e.category_b.toLowerCase().includes(q) &&
          !e.reason.toLowerCase().includes(q)
        ) {
          return false;
        }
      }
      return true;
    });
  }, [entries, filterRating, search]);

  // Stats
  const counts = useMemo(() => {
    const c: Record<string, number> = {};
    for (const e of entries) {
      c[e.rating] = (c[e.rating] ?? 0) + 1;
    }
    return c;
  }, [entries]);

  const xCount = counts['X'] ?? 0;
  const aCount = counts['A'] ?? 0;

  return (
    <div
      style={{
        marginTop: 24,
        borderRadius: 12,
        border: '1.5px solid #e5e7eb',
        backgroundColor: '#fff',
        overflow: 'hidden',
        boxShadow: '0 1px 4px rgba(0,0,0,0.06)',
      }}
    >
      {/* ---- Header ---- */}
      <button
        onClick={() => setCollapsed((c) => !c)}
        style={{
          width: '100%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '14px 20px',
          background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)',
          border: 'none',
          borderBottom: collapsed ? 'none' : '1.5px solid #e5e7eb',
          cursor: 'pointer',
          textAlign: 'left',
          gap: 16,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span style={{ fontSize: 18 }}>📊</span>
          <div>
            <div style={{ fontWeight: 700, fontSize: 15, color: '#1e293b' }}>
              SLP Relationship Chart
            </div>
            <div style={{ fontSize: 12, color: '#64748b', marginTop: 2 }}>
              {entries.length} category pairs rated
              {xCount > 0 && (
                <span style={{ marginLeft: 8, color: '#dc2626', fontWeight: 600 }}>
                  · {xCount} ✗ hazard separation{xCount > 1 ? 's' : ''}
                </span>
              )}
              {aCount > 0 && (
                <span style={{ marginLeft: 8, color: '#15803d', fontWeight: 600 }}>
                  · {aCount} ✓ adjacency requirement{aCount > 1 ? 's' : ''}
                </span>
              )}
            </div>
          </div>
        </div>
        <span style={{ fontSize: 18, color: '#64748b', transition: 'transform 0.2s', transform: collapsed ? 'rotate(0deg)' : 'rotate(180deg)' }}>
          ▾
        </span>
      </button>

      {/* ---- Body ---- */}
      {!collapsed && (
        <div style={{ padding: '16px 20px' }}>
          {/* Filter row */}
          <div
            style={{
              display: 'flex',
              gap: 12,
              marginBottom: 16,
              flexWrap: 'wrap',
              alignItems: 'center',
            }}
          >
            {/* Rating filter */}
            <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
              <span style={{ fontSize: 12, color: '#64748b', fontWeight: 600 }}>Filter:</span>
              <button
                onClick={() => setFilterRating('all')}
                style={{
                  padding: '3px 10px',
                  borderRadius: 8,
                  border: '1.5px solid',
                  borderColor: filterRating === 'all' ? '#6366f1' : '#e5e7eb',
                  backgroundColor: filterRating === 'all' ? '#eef2ff' : '#fff',
                  color: filterRating === 'all' ? '#4338ca' : '#6b7280',
                  fontWeight: 600,
                  fontSize: 12,
                  cursor: 'pointer',
                }}
              >
                All ({entries.length})
              </button>
              {ALL_RATINGS.filter((r) => counts[r]).map((r) => (
                <button
                  key={r}
                  onClick={() => setFilterRating(filterRating === r ? 'all' : r)}
                  style={{
                    padding: '3px 10px',
                    borderRadius: 8,
                    border: `1.5px solid ${filterRating === r ? RATING_META[r].border : '#e5e7eb'}`,
                    backgroundColor: filterRating === r ? RATING_META[r].bg : '#fff',
                    color: filterRating === r ? RATING_META[r].text : '#6b7280',
                    fontWeight: 600,
                    fontSize: 12,
                    cursor: 'pointer',
                  }}
                >
                  {r} ({counts[r]})
                </button>
              ))}
            </div>

            {/* Search */}
            <input
              type="text"
              placeholder="Search categories or reasons…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              style={{
                flex: 1,
                minWidth: 200,
                padding: '5px 12px',
                borderRadius: 8,
                border: '1.5px solid #e5e7eb',
                fontSize: 13,
                outline: 'none',
                color: '#1e293b',
              }}
            />
          </div>

          {/* Table */}
          <div style={{ overflowX: 'auto' }}>
            <table
              style={{
                width: '100%',
                borderCollapse: 'collapse',
                fontSize: 13,
              }}
            >
              <thead>
                <tr style={{ backgroundColor: '#f8fafc', borderBottom: '2px solid #e5e7eb' }}>
                  {['Category A', 'Category B', 'Rating', 'Reason', 'Source'].map((h) => (
                    <th
                      key={h}
                      style={{
                        padding: '10px 14px',
                        textAlign: 'left',
                        fontWeight: 700,
                        color: '#374151',
                        fontSize: 12,
                        letterSpacing: 0.5,
                        whiteSpace: 'nowrap',
                      }}
                    >
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {filtered.length === 0 ? (
                  <tr>
                    <td
                      colSpan={5}
                      style={{
                        padding: '24px',
                        textAlign: 'center',
                        color: '#9ca3af',
                        fontSize: 13,
                      }}
                    >
                      No entries match the current filter.
                    </td>
                  </tr>
                ) : (
                  filtered.map((entry, idx) => {
                    const isX = entry.rating === 'X';
                    const isRule = entry.source === 'rule';
                    return (
                      <tr
                        key={`${entry.category_a}-${entry.category_b}-${idx}`}
                        style={{
                          backgroundColor:
                            isX
                              ? '#fff5f5'
                              : isRule
                              ? '#fffbeb'
                              : idx % 2 === 0
                              ? '#fff'
                              : '#f9fafb',
                          borderBottom: '1px solid #f1f5f9',
                          transition: 'background 0.15s',
                        }}
                        onMouseEnter={(e) => {
                          (e.currentTarget as HTMLElement).style.backgroundColor = '#f0f9ff';
                        }}
                        onMouseLeave={(e) => {
                          (e.currentTarget as HTMLElement).style.backgroundColor =
                            isX ? '#fff5f5' : isRule ? '#fffbeb' : idx % 2 === 0 ? '#fff' : '#f9fafb';
                        }}
                      >
                        <td style={{ padding: '9px 14px', color: '#374151', fontWeight: 500 }}>
                          {entry.category_a}
                        </td>
                        <td style={{ padding: '9px 14px', color: '#374151', fontWeight: 500 }}>
                          {entry.category_b}
                        </td>
                        <td style={{ padding: '9px 14px', whiteSpace: 'nowrap' }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                            <RatingBadge rating={entry.rating as ClosenessRating} />
                            <span style={{ fontSize: 11, color: '#9ca3af' }}>
                              {RATING_META[entry.rating as ClosenessRating]?.label}
                            </span>
                          </div>
                        </td>
                        <td style={{ padding: '9px 14px', color: '#6b7280', maxWidth: 340 }}>
                          {entry.reason}
                        </td>
                        <td style={{ padding: '9px 14px', whiteSpace: 'nowrap' }}>
                          <SourceBadge source={entry.source as 'ai' | 'rule'} />
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>

          {/* Footer */}
          <div
            style={{
              marginTop: 12,
              padding: '10px 14px',
              backgroundColor: '#f8fafc',
              borderRadius: 8,
              fontSize: 12,
              color: '#64748b',
              display: 'flex',
              gap: 24,
              flexWrap: 'wrap',
            }}
          >
            {ALL_RATINGS.map((r) => (
              <span key={r} style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
                <RatingBadge rating={r} />
                <span style={{ color: RATING_META[r].text }}>{RATING_META[r].label}</span>
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
