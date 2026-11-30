"use server";

import { revalidatePath } from "next/cache";

import { enviarApi } from "@/lib/api";

export type EstadoWhatsApp = { erro?: string; etapa?: "codigo" | "pronto" };

const maiuscula = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);

export async function pedirCodigo(numero: string): Promise<EstadoWhatsApp> {
  if (numero.replace(/\D/g, "").length < 10) return { erro: "Informe o celular com DDD" };
  const r = await enviarApi("/v1/conta/whatsapp", "POST", { numero: numero.slice(0, 25) });
  if (!r.ok) return { erro: r.detalhe ? `${maiuscula(r.detalhe)}.` : "Não foi possível enviar o código" };
  revalidatePath("/alertas");
  return { etapa: "codigo" };
}

export async function confirmarCodigo(codigo: string): Promise<EstadoWhatsApp> {
  if (!/^\d{6}$/.test(codigo.trim())) return { erro: "O código tem 6 dígitos", etapa: "codigo" };
  const r = await enviarApi("/v1/conta/whatsapp/confirmar", "POST", { codigo: codigo.trim() });
  if (!r.ok) return { erro: r.detalhe ? `${maiuscula(r.detalhe)}.` : "Não foi possível confirmar", etapa: r.status === 410 || r.status === 409 ? undefined : "codigo" };
  revalidatePath("/alertas");
  return { etapa: "pronto" };
}

export async function removerWhatsApp(): Promise<void> {
  await enviarApi("/v1/conta/whatsapp", "DELETE");
  revalidatePath("/alertas");
}
