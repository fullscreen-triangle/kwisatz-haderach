import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';

// The desk's navigation on a phone: a bottom bar with the four places he goes most, and
// "More" for the rest. Shown only below 640 px (styles/desk-phone.css); on a wide screen
// the portfolio menu stays as it was. Rendered by pages/_app.js on every non-bare /desk page.

const MAIN = [
  ['/desk/console', 'Home', '◉'],
  ['/desk/brief', 'Today', '◷'],
  ['/desk/plan', 'Plan', '▤'],
  ['/desk/inbox', 'Inbox', '✉'],
];

const MORE = [
  ['/desk/work', 'Work'], ['/desk/projects', 'Projects'], ['/desk/documents', 'Documents'],
  ['/desk/forms', 'Forms'], ['/desk/finance', 'Money'], ['/desk/travel', 'Travel'],
  ['/desk/jobs', 'Jobs'], ['/desk/academic', 'Academic'], ['/desk/inbox-journals', 'Journals'],
  ['/desk/apartment', 'Apartment'], ['/desk/groceries', 'Groceries'], ['/desk/keys', 'Keys'],
  ['/desk/forges', 'Repositories'], ['/desk/repos', 'Repos (χ)'], ['/desk/runtime', 'Runtime'],
];

export default function DeskNav() {
  const { pathname } = useRouter();
  const [open, setOpen] = useState(false);
  useEffect(() => setOpen(false), [pathname]);
  const onMore = MORE.some(([h]) => h === pathname);

  return (
    <>
      {open && (
        <div className="desk-nav-sheet" role="dialog" aria-label="All desk pages" onClick={() => setOpen(false)}>
          <div className="desk-nav-sheet-body" onClick={e => e.stopPropagation()}>
            {MORE.map(([h, l]) => (
              <Link key={h} href={h} className={h === pathname ? 'on' : ''}>{l}</Link>
            ))}
          </div>
        </div>
      )}
      <nav className="desk-nav" aria-label="Desk">
        {MAIN.map(([h, l, icon]) => (
          <Link key={h} href={h} className={h === pathname ? 'on' : ''}>
            <span aria-hidden="true">{icon}</span>{l}
          </Link>
        ))}
        <button type="button" className={open || onMore ? 'on' : ''} onClick={() => setOpen(v => !v)} aria-expanded={open}>
          <span aria-hidden="true">⋯</span>More
        </button>
      </nav>
    </>
  );
}
