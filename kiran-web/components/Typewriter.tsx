"use client";

import { useEffect, useRef, useState } from "react";

/**
 * Reveals `text` progressively, like Kiran is speaking it. Runs once per
 * mount, so messages already in the transcript never re-type on re-render.
 */
export default function Typewriter({
  text,
  className,
  speed = 18,
}: {
  text: string;
  className?: string;
  speed?: number;
}) {
  const [shown, setShown] = useState("");
  const started = useRef(false);

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    // Reveal long messages in bigger chunks so it stays snappy.
    const step = text.length > 200 ? 3 : 1;
    let i = 0;
    const id = setInterval(() => {
      i += step;
      if (i >= text.length) {
        setShown(text);
        clearInterval(id);
      } else {
        setShown(text.slice(0, i));
      }
    }, speed);
    return () => clearInterval(id);
  }, [text, speed]);

  return <span className={className}>{shown || "​"}</span>;
}
