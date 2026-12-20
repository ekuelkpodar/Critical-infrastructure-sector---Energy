import { ContentDetailPage, detailMetadata } from "@/components/content";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("materials", (await params).slug); }
export default async function Page({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="materials" slug={slug} moduleHref="/resources" order={["what_it_is", "role_in_energy_sector", "typical_sources", "derived_product_categories", "resilience_considerations"]} />;
}
