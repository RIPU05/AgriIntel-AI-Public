"use client";

import { useEffect } from "react";

export function FocusSelectedRecord() {
  useEffect(() => { document.getElementById("selected-record-heading")?.focus(); }, []);
  return null;
}

export function FocusReturnedRecord() {
  useEffect(() => {
    const id = window.location.hash.match(/^#record-(\d+)$/)?.[1];
    if (!id) return;
    const links = document.querySelectorAll<HTMLAnchorElement>(`a[href*="/workspace/explore/fpos/${id}"]`);
    const visible = [...links].find(link => link.getClientRects().length > 0);
    visible?.focus();
    visible?.scrollIntoView({ block: "center" });
  }, []);
  return null;
}

export function FocusHeading({ id }: { id: string }) {
  useEffect(() => { document.getElementById(id)?.focus(); }, [id]);
  return null;
}
