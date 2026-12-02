import { useEffect, useState } from 'react';

// True below the phone breakpoint. The desk's CSS (styles/desk-phone.css) uses the same
// 640 px, so a page that swaps its layout in JS and the shared CSS agree on what a phone is.
export const PHONE_MAX = 640;

export default function useNarrow(max = PHONE_MAX) {
  const [narrow, setNarrow] = useState(false);   // false on the server; set on mount
  useEffect(() => {
    const mq = window.matchMedia(`(max-width: ${max}px)`);
    const on = () => setNarrow(mq.matches);
    on();
    mq.addEventListener ? mq.addEventListener('change', on) : mq.addListener(on);
    return () => (mq.removeEventListener ? mq.removeEventListener('change', on) : mq.removeListener(on));
  }, [max]);
  return narrow;
}
