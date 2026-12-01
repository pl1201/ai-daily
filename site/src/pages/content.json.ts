// Manifest cho trang Ôn tập (và cache offline): câu quiz và định nghĩa thuật ngữ.
import { getLessons, getTerms } from "../lib/content";

export async function GET() {
  const [lessons, terms] = await Promise.all([getLessons(), getTerms()]);
  const body = {
    lessons: lessons.map((l) => ({
      slug: l.id,
      title: l.data.title,
      track: l.data.track,
      order: l.data.order,
      quiz: l.data.quiz,
    })),
    terms: terms.map((t) => ({ slug: t.id, term: t.data.term, definition: t.data.definition })),
  };
  return new Response(JSON.stringify(body), { headers: { "content-type": "application/json" } });
}
