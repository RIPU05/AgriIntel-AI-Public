import Image from "next/image";
import Link from "next/link";

type BrandLogoProps = { tone?: "light" | "dark"; compact?: boolean; href?: string };

/** The symbol and wordmark share the locked SVG geometry across all shells. */
export function BrandLogo({ tone = "light", compact = false, href = "/" }: BrandLogoProps) {
  const src = tone === "dark" ? "/brand/logo-dark.svg" : "/brand/logo-primary.svg";
  return (
    <Link className={`brand-logo${compact ? " brand-logo--compact" : ""}`} href={href} aria-label="AgriIntel AI home">
      <Image src={src} alt="AgriIntel AI" width={370} height={72} priority={href === "/"} unoptimized />
    </Link>
  );
}
