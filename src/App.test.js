import { render, screen } from '@testing-library/react';
import App from './App';

test('shows the name, now section and project links', () => {
  render(<App />);
  expect(screen.getByRole('heading', { level: 1, name: 'Yejin Kong' })).toBeInTheDocument();
  expect(screen.getByRole('heading', { name: 'now' })).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'email' })).toHaveAttribute('href', expect.stringMatching(/^mailto:/));
  expect(screen.getAllByRole('link', { name: /^demo/ })).toHaveLength(3);
});
