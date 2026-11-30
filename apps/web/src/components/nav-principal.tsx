"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { cn } from "@/lib/utils";

type LinkNav = { href: string; rotulo: string; curto?: string };

/** Links do cabeçalho em telas largas. A página atual fica marcada com um traço azul embaixo. */
export function NavPrincipal({ links }: { links: LinkNav[] }) {
  const caminho = usePathname();
  return (
    <nav aria-label="Principal" className="hidden items-center xl:flex">
      {links.map((l) => {
        const atual = caminho === l.href || caminho.startsWith(`${l.href}/`);
        return (
          <Link
            key={l.href}
            href={l.href}
            aria-current={atual ? "page" : undefined}
            className={cn(
              "relative flex h-16 items-center px-2.5 text-[13px] font-medium text-muted-foreground transition-colors hover:text-foreground",
              "after:absolute after:inset-x-2.5 after:bottom-0 after:h-0.5 after:rounded-full after:bg-transparent",
              atual && "text-foreground after:bg-azul",
            )}
          >
            {l.curto ?? l.rotulo}
          </Link>
        );
      })}
    </nav>
  );
}
