import { ContentDetailPage, detailMetadata } from "@/components/content";
import { SegmentStats } from "@/components/SegmentStats";
import { SubsectorData } from "@/components/SubsectorData";

type P = { params: Promise<{ slug: string }> };
export async function generateMetadata({ params }: P) { return detailMetadata("segments", (await params).slug); }
const ORDER = ["what_it_is", "why_it_matters", "major_product_families", "value_chain", "key_uses", "trends", "sustainability"];

export default async function Segment({ params }: P) {
  const { slug } = await params;
  return <ContentDetailPage table="segments" slug={slug} moduleHref={`/segments/${slug}`} order={ORDER}
    before={(d) => <div className="space-y-5"><SubsectorData slug={slug} />{(d.naics ?? []).length > 0 && <SegmentStats codes={d.naics ?? []} />}</div>} />;
}
