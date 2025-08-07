import React, { useState } from 'react';

type Props = {
  questions: string[];
  onSubmit: (answers: Record<string, string>) => void;
};

export default function QuestionForm({ questions, onSubmit }: Props) {
  const [answers, setAnswers] = useState<Record<string, string>>({});

  function handleChange(key: string, value: string) {
    setAnswers((prev) => ({ ...prev, [key]: value }));
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    onSubmit(answers);
  }

  return (
    <form onSubmit={handleSubmit}>
      {questions.map((q) => (
        <div key={q} style={{ marginBottom: '1rem' }}>
          <label>
            {q}
            <input
              type="text"
              required
              value={answers[q] || ''}
              onChange={(e) => handleChange(q, e.target.value)}
            />
          </label>
        </div>
      ))}
      <button type="submit">Generate Document</button>
    </form>
  );
} 