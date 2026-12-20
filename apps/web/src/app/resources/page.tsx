import type { Metadata } from "next";
import { Badge } from "@atlas/ui";
import { ContentBrowser } from "@/components/ContentBrowser";
import { getList } from "@/components/content";
import { PageHeader, crumbsFor } from "@/components/PageHeader";

const DESCRIPTION = "The primary resources and energy carriers the sector depends on - crude oil, natural gas and its liquids, coal, uranium, wind, sunlight, falling water, geothermal heat, biomass, hydrogen and the critical minerals that modern energy equipment needs - and what each becomes.";
export const metadata: Metadata = { title: "Energy Resources", description: DESCRIPTION };

export default async function Page() {
  const list = await getList("materials");
  return (
    <div>
      <PageHeader title="Energy Resources" crumbs={crumbsFor("/resources")} badges={<Badge>{list.count} resources</Badge>} description={DESCRIPTION} />
      <ContentBrowser items={list.items} noun="resources" />
    </div>
  );
}
