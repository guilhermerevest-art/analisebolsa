import { formatarData, formatarNumero, formatarPct } from "@/lib/formato";
import type { Indice } from "@/lib/tipos-api";
import { cn } from "@/lib/utils";

const L = 1200;
const A = 260;

/**
 * Ibovespa em 12 meses, desenhado no servidor como SVG na largura toda do hero.
 * A linha termina num ponto com o último fechamento; máxima e mínima ficam marcadas.
 */
export function PainelIbovespa({ indice, className }: { indice: Indice; className?: string }) {
  const pontos = indice.pontos;
  if (pontos.length < 2) return null;
  const valores = pontos.map((p) => p.valor);
  const min = Math.min(...valores);
  const max = Math.max(...valores);
  const folga = (max - min) * 0.1 || 1;
  const y = (v: number) => A - ((v - (min - folga)) / (max - min + 2 * folga)) * A;
  const x = (i: number) => (i / (pontos.length - 1)) * L;
  const linha = pontos.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(p.valor).toFixed(1)}`).join("");
  const area = `${linha}L${L},${A}L0,${A}Z`;

  const primeiro = pontos[0];
  const ultimo = pontos.at(-1)!;
  const variacao = (ultimo.valor / primeiro.valor - 1) * 100;
  const iMax = valores.indexOf(max);
  const iMin = valores.indexOf(min);
  const subiu = variacao >= 0;

  return (
    <figure className={cn("grid gap-4", className)}>
      <figcaption className="flex flex-wrap items-baseline justify-between gap-x-8 gap-y-1">
        <p className="flex flex-wrap items-baseline gap-x-3">
          <span className="text-sm text-muted-foreground">Ibovespa</span>
          <span className="font-display text-2xl font-semibold tracking-tight tabular-nums">{formatarNumero(ultimo.valor, 0)} pontos</span>
          <span className={cn("text-sm font-semibold tabular-nums", subiu ? "text-positivo" : "text-destructive")}>{formatarPct(variacao)} em 12 meses</span>
        </p>
        <p className="text-sm text-muted-foreground">
          De {formatarData(primeiro.data)} a {formatarData(ultimo.data)}
        </p>
      </figcaption>

      <div className="relative">
        <svg
          viewBox={`0 0 ${L} ${A}`}
          preserveAspectRatio="none"
          className="block h-40 w-full overflow-visible sm:h-56 lg:h-64"
          role="img"
          aria-label={`Gráfico do Ibovespa em 12 meses: de ${formatarNumero(primeiro.valor, 0)} para ${formatarNumero(ultimo.valor, 0)} pontos, com máxima de ${formatarNumero(max, 0)} e mínima de ${formatarNumero(min, 0)}`}
        >
          <defs>
            <linearGradient id="ibov-area" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="var(--azul)" stopOpacity="0.18" />
              <stop offset="100%" stopColor="var(--azul)" stopOpacity="0" />
            </linearGradient>
          </defs>
          {[0.25, 0.5, 0.75].map((f) => (
            <line key={f} x1="0" x2={L} y1={A * f} y2={A * f} stroke="var(--border)" strokeDasharray="2 6" vectorEffect="non-scaling-stroke" />
          ))}
          <path d={area} fill="url(#ibov-area)" className="motion-safe:animate-[surgir_900ms_ease-out_600ms_both]" />
          <path
            d={linha}
            fill="none"
            stroke="var(--azul)"
            strokeWidth="2"
            strokeLinejoin="round"
            vectorEffect="non-scaling-stroke"
            pathLength={1}
            strokeDasharray="1"
            className="motion-safe:animate-[desenhar_1.6s_cubic-bezier(0.65,0,0.35,1)_both]"
          />
        </svg>
        {/* O ponto final fica fora do SVG para não ser achatado pelo preserveAspectRatio. */}
        <span
          aria-hidden
          className="absolute size-2.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-azul ring-4 ring-background motion-safe:animate-[surgir_300ms_ease-out_1.5s_both]"
          style={{ left: "100%", top: `${(y(ultimo.valor) / A) * 100}%` }}
        />
        <Marcador x={x(iMax) / L} y={y(max) / A} texto={`máxima ${formatarNumero(max, 0)}`} acima />
        <Marcador x={x(iMin) / L} y={y(min) / A} texto={`mínima ${formatarNumero(min, 0)}`} />
      </div>
    </figure>
  );
}

function Marcador({ x, y, texto, acima }: { x: number; y: number; texto: string; acima?: boolean }) {
  return (
    <span
      aria-hidden
      className={cn(
        "pointer-events-none absolute whitespace-nowrap rounded bg-background/80 px-1.5 text-xs text-muted-foreground tabular-nums",
        acima ? "-translate-y-[140%]" : "translate-y-[40%]",
        x > 0.85 ? "-translate-x-full" : x < 0.15 ? "" : "-translate-x-1/2",
      )}
      style={{ left: `${x * 100}%`, top: `${y * 100}%` }}
    >
      {texto}
    </span>
  );
}
