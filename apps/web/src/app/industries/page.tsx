import type { Metadata } from "next";
import { Badge, Card, CardTitle, SourceList } from "@atlas/ui";
import { BarChart } from "@/components/charts";
import { PageHeader, crumbsFor } from "@/components/PageHeader";
import { IndustryTable } from "@/components/tables";
import { api } from "@/lib/api";
import { sourceLine } from "@/lib/series";

export const metadata: Metadata = { title: "Energy Industries", description: "The NAICS energy industries - electric power, natural gas distribution, oil and gas extraction, coal mining, refining, pipelines and terminals - with establishment counts." };

export default async function Industries() {
  const d = await api<any>("/industries");
  const codes = new Set(d.industries.map((i: any) => i.code));
  const groups = d.industries.filter((i: any) => (!i.parent || !codes.has(i.parent)) && i.establishments != null);
  return (
    <div className="space-y-6">
      <PageHeader title="Energy Industries" crumbs={crumbsFor("/industries")} badges={<><Badge tone="accent">NAICS 2022 · energy footprint</Badge><Badge>{d.industries.length} categories</Badge></>}
        description="The official industry classifications that make up the statistical footprint of the energy sector. Browse each family from its top level down to individual industries; County Business Patterns counts cover establishments with paid employees and exclude most government-owned utilities." />
      <Card>
        <CardTitle sub={`Establishments with paid employees, ${d.establishments_period}. Select a bar to open the industry group.`}>Energy industry families compared</CardTitle>
        <BarChart title={`Establishments by energy industry family, ${d.establishments_period}`} unit="establishments" horizontal labels categories={groups.map((g: any) => `${g.code} ${g.title.replace(/ (Manufacturing|Generation)$/, "")}`)}
          series={[{ name: "Establishments", data: groups.map((g: any) => g.establishments) }]} links={groups.map((g: any) => `/industries/${g.code}`)} source={sourceLine(d.establishments_provenance)} />
      </Card>
      <Card>
        <CardTitle sub="Sortable. A dash means the count is not in the loaded extract — it does not mean zero.">Full taxonomy</CardTitle>
        <IndustryTable rows={d.industries} period={d.establishments_period} />
      </Card>
      <Card><SourceList sources={d.sources} /></Card>
    </div>
  );
}
