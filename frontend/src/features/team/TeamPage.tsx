import { PageWrapper, PageHeader } from '@/components/layout/PageWrapper';

const members = [
  { name: 'Sarvesh Barale',    role: 'Team Member' },
  { name: 'Himani Bhurkunde', role: 'Team Member' },
  { name: 'Anushka Kannawar', role: 'Team Member' },
  { name: 'Kedar Jasud',      role: 'Team Member' },
];

const advisors = [
  { name: 'Mrs. Laxmi Kale',      role: 'Project Guide' },
  { name: 'Dr. Vaishali Wangekar', role: 'Head of Department' },
];

function initials(name: string) {
  return name
    .split(' ')
    .filter(Boolean)
    .map((w) => w[0].toUpperCase())
    .slice(0, 2)
    .join('');
}

function Card({ name, role }: { name: string; role: string }) {
  return (
    <div className="card p-6 flex flex-col items-center gap-3 text-center">
      <div className="flex h-16 w-16 items-center justify-center rounded-full bg-brand-primary/10 text-brand-primary font-bold text-xl">
        {initials(name)}
      </div>
      <div>
        <p className="font-semibold text-ink-primary">{name}</p>
        <p className="text-sm text-ink-muted mt-0.5">{role}</p>
      </div>
    </div>
  );
}

export default function TeamPage() {
  return (
    <PageWrapper narrow>
      <PageHeader
        title="Our Team"
        subtitle="The people behind Kochi Metro Intelligence System"
      />

      <section className="mb-10">
        <h2 className="text-xs font-semibold uppercase tracking-widest text-ink-muted mb-4">
          Team Members
        </h2>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          {members.map((m) => (
            <Card key={m.name} {...m} />
          ))}
        </div>
      </section>

      <section>
        <h2 className="text-xs font-semibold uppercase tracking-widest text-ink-muted mb-4">
          Faculty
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {advisors.map((a) => (
            <Card key={a.name} {...a} />
          ))}
        </div>
      </section>
    </PageWrapper>
  );
}
