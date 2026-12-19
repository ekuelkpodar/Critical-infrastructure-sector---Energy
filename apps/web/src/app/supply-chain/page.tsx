import type { Metadata } from "next";
import { Suspense } from "react";
import { Badge, Loading } from "@atlas/ui";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { api } from "@/lib/api";
import { SupplyChainExplorer } from "./SupplyChainExplorer";

export const metadata: Metadata = { title: "Energy Value Chain", description: "How primary resources become fuels and electricity and reach end users, shown as category-level value chains with evidence status." };

export default async function Page() {
  const d = await api<any>("/supply-chain");
  return (
    <div>
      <PageHeader title="Supply Chain Intelligence" crumbs={crumbsFor("/supply-chain")} badges={<><Badge>{d.nodes.length} industry categories</Badge><Badge>{d.links.length} relationships</Badge><Badge tone="accent">No company-to-company links</Badge></>}
        description="How primary energy resources are extracted, processed, transported, stored, converted to electricity and delivered to end users. Relationships are between categories, each labelled with its confidence and evidence status." />
      <Suspense fallback={<Loading />}><SupplyChainExplorer data={d} /></Suspense>
    </div>
  );
}
