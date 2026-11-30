"use client";

import { CheckCircle2, MessageCircle } from "lucide-react";
import { useState, useTransition } from "react";

import { Campo } from "@/components/campo";
import { Button } from "@/components/ui/button";
import { confirmarCodigo, type EstadoWhatsApp, pedirCodigo, removerWhatsApp } from "@/lib/acoes-whatsapp";
import type { WhatsApp } from "@/lib/tipos-api";

/** Cadastro do WhatsApp em duas etapas: número e código recebido no próprio WhatsApp. */
export function CartaoWhatsApp({ status }: { status: WhatsApp }) {
  const [estado, setEstado] = useState<EstadoWhatsApp>(status.numero && !status.confirmado ? { etapa: "codigo" } : {});
  const [trocar, setTrocar] = useState(false);
  const [pendente, iniciar] = useTransition();

  if (!status.disponivel) {
    return (
      <p className="text-sm text-muted-foreground">
        O envio pelo WhatsApp está sendo configurado. Seus alertas continuam sendo avaliados e aparecem abaixo quando disparam.
      </p>
    );
  }

  if (status.confirmado && !trocar) {
    return (
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="flex items-center gap-2 text-sm">
          <CheckCircle2 className="size-4 text-emerald-600 dark:text-emerald-400" aria-hidden />
          Alertas chegam no WhatsApp <span className="font-medium tabular-nums">{status.numero}</span>
        </p>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={() => setTrocar(true)}>
            Trocar número
          </Button>
          <Button variant="ghost" size="sm" disabled={pendente} onClick={() => iniciar(() => removerWhatsApp())}>
            Remover
          </Button>
        </div>
      </div>
    );
  }

  if (estado.etapa === "codigo" && !trocar) {
    return (
      <form
        className="grid gap-3 sm:grid-cols-[minmax(0,16rem)_auto_auto] sm:items-end"
        onSubmit={(e) => {
          e.preventDefault();
          const codigo = String(new FormData(e.currentTarget).get("codigo") ?? "");
          iniciar(async () => setEstado(await confirmarCodigo(codigo)));
        }}
      >
        <Campo
          nome="codigo"
          rotulo={`Código enviado para ${status.numero ?? "o seu WhatsApp"}`}
          inputMode="numeric"
          autoComplete="one-time-code"
          maxLength={6}
          placeholder="000000"
          erro={estado.erro}
          autoFocus
        />
        <Button type="submit" disabled={pendente}>
          Confirmar
        </Button>
        <Button type="button" variant="ghost" onClick={() => { setEstado({}); setTrocar(true); }}>
          Usar outro número
        </Button>
      </form>
    );
  }

  return (
    <form
      className="grid gap-3 sm:grid-cols-[minmax(0,16rem)_auto] sm:items-end"
      onSubmit={(e) => {
        e.preventDefault();
        const numero = String(new FormData(e.currentTarget).get("numero") ?? "");
        iniciar(async () => {
          const r = await pedirCodigo(numero);
          setEstado(r);
          if (r.etapa === "codigo") setTrocar(false);
        });
      }}
    >
      <Campo nome="numero" rotulo="Celular com DDD" type="tel" inputMode="tel" autoComplete="tel-national" placeholder="(11) 91234-5678" erro={estado.erro} />
      <Button type="submit" disabled={pendente}>
        <MessageCircle className="size-4" aria-hidden />
        Enviar código
      </Button>
    </form>
  );
}
