import Link from "next/link";

import { formatarData, formatarNumero } from "@/lib/formato";
import { PRESETS, urlPreset } from "@/lib/screener";
import type { SinaisDoDia } from "@/lib/tipos-api";
import { cn } from "@/lib/utils";

const COR_TOM = { positivo: "bg-positivo", atencao: "bg-amber-500", neutro: "bg-azul" } as const;

// Sinais com um filtro pronto parecido no screener.
const preset = (id: string) => urlPreset(PRESETS.find((p) => p.id === id)!);
const NO_SCREENER: Record<string, string> = { maxima_52s: preset("maxima-52s"), minima_52s: preset("minima-52s") };

// A API manda a frase no plural ("{n} ativos renovaram..."); com 1 ativo, o verbo vai ao singular.
const SINGULAR: Record<string, string> = { renovaram: "renovou", tiveram: "teve", passaram: "passou", "estão": "está", negociaram: "negociou" };
const concordar = (frase: string, total: number) => {
  if (total !== 1) return frase;
  const [verbo, ...resto] = frase.split(" ");
  return [SINGULAR[verbo] ?? verbo, ...resto].join(" ");
};

const LEGENDA = [
  { tom: "positivo", rotulo: "sinal de alta" },
  { tom: "atencao", rotulo: "sinal de atenção" },
  { tom: "neutro", rotulo: "sinal neutro" },
] as const;

export function SinaisDeHoje({ dados }: { dados: SinaisDoDia }) {
  if (!dados.data || dados.sinais.length === 0) return null;
  return (
    <section aria-labelledby="sinais" className="grid gap-6">
      <div className="flex flex-wrap items-end justify-between gap-x-10 gap-y-3">
        <div>
          <h2 id="sinais" className="text-3xl font-semibold tracking-tight">
            Sinais de hoje
          </h2>
          <p className="mt-2 max-w-2xl text-muted-foreground">
            O que os indicadores técnicos mostraram no pregão de {formatarData(dados.data)}, entre os ativos com liquidez para a análise. São
            descrições dos dados, não indicações de compra ou venda.
          </p>
        </div>
        <ul aria-label="Legenda das cores" className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground">
          {LEGENDA.map((l) => (
            <li key={l.tom} className="flex items-center gap-1.5">
              <span className={cn("size-2 rounded-full", COR_TOM[l.tom])} aria-hidden />
              {l.rotulo}
            </li>
          ))}
        </ul>
      </div>
      <ul className="grid overflow-hidden rounded-xl border bg-card lg:grid-cols-2">
        {dados.sinais.map((s) => (
          <li key={s.codigo} className="grid grid-cols-[3.25rem_minmax(0,1fr)] items-start gap-x-3 px-4 shadow-[1px_0_0_var(--border),0_1px_0_var(--border)] py-4 sm:px-5">
            <span className="flex items-center gap-2" aria-hidden>
              <span className={cn("size-2 shrink-0 rounded-full", COR_TOM[s.tom])} />
              <span className="font-display text-2xl font-semibold leading-none tracking-tight tabular-nums">{formatarNumero(s.total, 0)}</span>
            </span>
            <div className="grid gap-2">
              <p className="text-sm leading-snug">
                <span className="sr-only">{formatarNumero(s.total, 0)} </span>
                {s.total === 1 ? "ativo" : "ativos"} {concordar(s.frase, s.total)}
                <span className="sr-only"> ({LEGENDA.find((l) => l.tom === s.tom)?.rotulo})</span>
              </p>
              <div className="flex flex-wrap items-center gap-1.5">
                {s.exemplos.map((e) => (
                  <Link
                    key={e.ticker}
                    href={`/ativo/${e.ticker}`}
                    title={e.nome}
                    className="rounded border border-input px-1.5 py-0.5 text-xs font-medium tabular-nums transition-colors hover:border-azul hover:text-azul"
                  >
                    {e.ticker}
                  </Link>
                ))}
                {NO_SCREENER[s.codigo] && (
                  <Link href={NO_SCREENER[s.codigo]} className="px-1 text-xs text-azul underline-offset-2 hover:underline">
                    Ver todos no screener
                  </Link>
                )}
              </div>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
