import { Compass, HeartPulse, Leaf, Microscope, ShieldCheck, Users2 } from "lucide-react"

import { SiteFooter } from "@/components/site-footer"
import { SiteHeader } from "@/components/site-header"

const timeline = [
  {
    year: "2007",
    title: "Şirkətin yaranması",
    description:
      "Agrovet fəaliyyətə başlayaraq Azərbaycan bazarında baytarlıq preparatlarının distribyusiyasına start verdi.",
  },
  {
    year: "2012",
    title: "Qlobal şəbəkə",
    description:
      "Avropa və Asiya istehsalçıları ilə strateji müqavilələr imzalanaraq portfel genişləndirildi.",
  },
  {
    year: "2018",
    title: "AI əsaslı kataloq",
    description:
      "Simptom əsaslı tövsiyə sistemi hazırlanaraq Agrovet kataloquna inteqrasiya olundu və rəqəmsal transformasiya başladı.",
  },
  {
    year: "2024",
    title: "400+ məhsul",
    description:
      "Baytarlıq preparatları və yem əlavələrinin sayı 400-ü keçdi, ölkə üzrə qeydiyyat tamamlandı və innovasiya mərkəzi quruldu.",
  },
]

const pillars = [
  {
    title: "Müştəri etibarı",
    description:
      "Region daxilində 1 500+ təsərrüfat və klinika ilə uzunmüddətli tərəfdaşlıq qurmuşuq.",
    icon: Users2,
  },
  {
    title: "Elmi innovasiya",
    description:
      "Klinik tədqiqatlara əsaslanan formulalar və AI ilə dəstəklənən seçim mexanizmi hazırlayırıq.",
    icon: Microscope,
  },
  {
    title: "Keyfiyyət və təhlükəsizlik",
    description:
      "Hər məhsul beynəlxalq GMP/GDP sertifikatları və yerli nəzarət sınaqları ilə təsdiqlənir.",
    icon: ShieldCheck,
  },
]

const commitments = [
  {
    title: "Sahə üzrə məsləhət",
    copy:
      "Baytar həkimlərimiz təsərrüfatın bio-təhlükəsizliyi, vaksinasiya planları və yem strategiyasını optimallaşdırır.",
    icon: Compass,
  },
  {
    title: "Sağlamlıq və rifah",
    copy:
      "Heyvan rifahı və davamlı istehsal üçün profilaktik yanaşmanı prioritetləşdiririk.",
    icon: HeartPulse,
  },
  {
    title: "Dayanıqlılıq",
    copy:
      "Karbon izimizi azaltmaq üçün bioməsul təchizatı və çevik logistika həllərinə sərmayə qoyuruq.",
    icon: Leaf,
  },
]

export const metadata = {
  title: "Haqqımızda | Agrovet Azerbaijan",
  description: "Agrovet şirkətinin missiyası, dəyərləri və inkişaf tarixi haqqında məlumat.",
}

export default function AboutPage() {
  return (
    <div className="min-h-screen">
      <SiteHeader />
      <main className="flex flex-col pb-24">
        <section className="page-section pt-12">
          <div className="relative overflow-hidden rounded-[2.5rem] border border-border bg-surface px-8 py-14 text-left shadow-subtle md:px-12">
            <div className="pointer-events-none absolute -left-24 top-1/2 h-72 w-72 -translate-y-1/2 rounded-full bg-accent/25 blur-3xl" />
            <div className="pointer-events-none absolute -right-32 top-10 h-80 w-80 rounded-full bg-brand/15 blur-3xl" />

            <div className="relative grid gap-10 md:grid-cols-[1.1fr_0.9fr]">
              <div className="space-y-6">
                <BadgeHeadline />
                <h1 className="text-3xl font-semibold tracking-tight text-foreground md:text-4xl">
                  Agrovet – Azərbaycanın baytarlıq ekosistemində etibarlı innovasiya tərəfdaşı
                </h1>
                <p className="max-w-2xl text-sm text-muted md:text-base">
                  2007-dən bəri heyvandarlıq və quşçuluq təsərrüfatları üçün yüksək keyfiyyətli baytarlıq preparatları,
                  yem əlavələri və ekspert konsultinqlə xidmət göstəririk. Məqsədimiz – rəqəmsal alətlər və qlobal
                  partnyor şəbəkəsi vasitəsilə təsərrüfatların sağlamlıq göstəricilərini maksimuma çatdırmaqdır.
                </p>
              </div>
              <div className="grid gap-4 rounded-3xl border border-border bg-surface/80 p-6 backdrop-blur-sm">
                <AboutMetric value="400+" label="Qeydiyyatlı preparat və yem əlavəsi" />
                <AboutMetric value="20+" label="Qlobal istehsalçı partnyor" />
                <AboutMetric value="92%" label="AI tövsiyələrinin təsdiqlənmiş uyğunluğu" />
              </div>
            </div>
          </div>
        </section>

        <section className="page-section pt-0">
          <h2 className="text-lg font-semibold text-foreground">Bizi fərqləndirən sütunlar</h2>
          <div className="mt-8 grid gap-4 md:grid-cols-3">
            {pillars.map(({ title, description, icon: Icon }) => (
              <div
                key={title}
                className="card group flex flex-col gap-3 rounded-2xl border border-border bg-surface p-6 transition duration-500 hover:-translate-y-1 hover:border-brand/40 hover:shadow-lg"
              >
                <Icon className="h-8 w-8 text-brand transition duration-500 group-hover:scale-110" />
                <h3 className="text-base font-semibold text-foreground">{title}</h3>
                <p className="text-sm text-muted">{description}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="page-section pt-0">
          <h2 className="text-lg font-semibold text-foreground">İnkişaf xətti</h2>
          <div className="relative mt-10 space-y-10 border-l border-border/80 pl-8">
            {timeline.map((item, index) => (
              <div
                key={item.year}
                className="relative animate-in fade-in slide-in-from-left-8"
                style={{ animationDelay: `${index * 90}ms` }}
              >
                <span className="absolute -left-10 top-1.5 grid h-6 w-6 place-items-center rounded-full border border-brand bg-surface text-xs font-semibold text-brand">
                  {index + 1}
                </span>
                <div className="space-y-2 rounded-2xl border border-border bg-surface px-5 py-4 shadow-sm">
                  <p className="text-xs font-semibold uppercase tracking-[0.25em] text-brand">{item.year}</p>
                  <h3 className="text-base font-semibold text-foreground">{item.title}</h3>
                  <p className="text-sm text-muted">{item.description}</p>
                </div>
              </div>
            ))}
          </div>
        </section>

        <section className="page-section pt-0">
          <h2 className="text-lg font-semibold text-foreground">Dəyərlərimiz</h2>
          <div className="mt-8 grid gap-4 md:grid-cols-3">
            {commitments.map(({ title, copy, icon: Icon }) => (
              <div key={title} className="card flex flex-col gap-3 rounded-2xl border border-border bg-surface px-5 py-4">
                <Icon className="h-6 w-6 text-brand" />
                <h3 className="text-base font-semibold text-foreground">{title}</h3>
                <p className="text-sm text-muted">{copy}</p>
              </div>
            ))}
          </div>
        </section>
      </main>
      <SiteFooter />
    </div>
  )
}

function BadgeHeadline() {
  return (
    <span className="inline-flex items-center gap-2 rounded-full border border-border bg-surface/80 px-4 py-1 text-xs font-semibold uppercase tracking-[0.28em] text-muted">
      Agrovet MMC
    </span>
  )
}

function AboutMetric({ value, label }: { value: string; label: string }) {
  return (
    <div className="flex items-center justify-between rounded-xl border border-border/80 bg-surface px-4 py-3">
      <span className="text-2xl font-semibold text-brand">{value}</span>
      <p className="text-xs text-muted text-right leading-snug">{label}</p>
    </div>
  )
}
