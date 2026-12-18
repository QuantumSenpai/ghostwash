"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { PhantomMark } from "./ui/PhantomMark";

const links = [
  { href: "/studio", label: "Humanize" },
  { href: "/inspect", label: "Inspect" },
  { href: "/compare", label: "Compare" },
  { href: "/style", label: "Styles" },
  { href: "/faq", label: "FAQ" },
];

export function Header() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  return (
    <header className={`site-header ${pathname === "/" ? "site-header-landing" : ""}`}>
      <div className="landing-width site-header-inner">
        <Link href="/" onClick={() => setOpen(false)} className="site-brand" aria-label="Ghostwash home">
          <PhantomMark size={22} /><span>ghostwash</span>
        </Link>
        <button type="button" className="site-menu" aria-expanded={open} aria-controls="site-nav"
          onClick={() => setOpen(!open)}>
          {open ? "Close" : "Menu"} <span aria-hidden="true">{open ? "×" : "≡"}</span>
        </button>
        <nav id="site-nav" className={`site-nav ${open ? "site-nav-open" : ""}`} aria-label="Main navigation">
          {links.map(({ href, label }) => (
            <Link key={href} href={href} aria-current={pathname === href ? "page" : undefined} onClick={() => setOpen(false)}>
              {label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
