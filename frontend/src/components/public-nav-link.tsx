"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";

export function PublicNavLink({ href, children, className }: { href: string; children: ReactNode; className?: string }) {
  const pathname = usePathname();
  return <Link href={href} className={className} aria-current={pathname === href ? "page" : undefined}>{children}</Link>;
}
