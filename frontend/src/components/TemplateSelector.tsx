import React from 'react';
import { TemplateMeta } from '../types';

type Props = {
  templates: TemplateMeta[];
  selectedId: string | undefined;
  onSelect: (id: string) => void;
};

export default function TemplateSelector({ templates, selectedId, onSelect, children }: Props & { children?: React.ReactNode }) {
  return (
    <div style={{ marginBottom: '1.5rem' }}>
      <label>
        Choose template:
        <select
          value={selectedId || ''}
          onChange={(e) => onSelect(e.target.value)}
        >
          <option value="" disabled>
            -- select --
          </option>
          {templates.map((t) => (
            <option key={t.id} value={t.id}>
              {t.name}
            </option>
          ))}
        </select>
      </label>
      {children}
    </div>
  );
} 