import { Icon } from "../components/Icon";

const steps = [
  { icon: "rule", title: "Simple rules", body: "Looks for missing values, stuck numbers, and sudden jumps." },
  { icon: "query_stats", title: "Recent pattern", body: "Compares this reading with the last few readings." },
  { icon: "science", title: "Does it make sense?", body: "Temperature and humidity should fit together." },
  { icon: "hub", title: "Together", body: "Flags when two or more of temperature, pressure and humidity look wrong at once." },
  { icon: "psychology", title: "Pattern model", body: "Learns the usual mix of the three readings and marks unusual combinations." },
  { icon: "public", title: "Nearby weather", body: "For city weather, compares a few nearby public places. Not official neighbour stations." },
];

const notes = [
  "This is not a weather forecast or flood warning",
  "An alert is a likely problem with evidence, not a confirmed broken sensor",
  "Suggested values are estimates. The original reading is kept",
  "City weather comes from a public website, not a roof weather station",
  "The health score is for this session, not a failure date",
  "No hardware sensor is plugged in on this demo",
];

export function AboutPage() {
  return (
    <div className="flex flex-col w-full">
      <section className="bg-surface-card rounded-xl p-4 sm:p-space-md shadow-sm mb-space-lg">
        <div className="flex flex-col lg:flex-row lg:items-end lg:justify-between gap-space-md">
          <div>
            <span className="font-label-ui text-label-ui uppercase tracking-wider text-secondary font-semibold">Plain explanation</span>
            <h1 className="font-headline-xl text-[26px] sm:text-headline-xl text-primary font-bold tracking-tight">How it works</h1>
            <p className="font-body-md text-on-surface-variant mt-1 max-w-3xl">
              SkyGuard checks temperature, pressure and humidity. If a reading looks faulty or the three numbers do not fit, it raises an alert. The original reading is never overwritten.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-space-sm">
            <span className="px-3 py-1.5 rounded-lg bg-surface-container-low font-label-ui text-label-ui text-on-surface-variant">Only three numbers</span>
            <span className="px-3 py-1.5 rounded-lg bg-secondary-fixed text-on-primary-fixed font-label-ui text-label-ui">Software demo</span>
          </div>
        </div>
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-12 gap-space-lg mb-space-lg">
        <article className="lg:col-span-7 bg-surface-card rounded-xl p-4 sm:p-space-lg shadow-sm">
          <div className="flex items-center gap-2 mb-space-md">
            <Icon name="verified" className="text-secondary" />
            <h2 className="font-headline-md text-primary">The score</h2>
          </div>
          <p className="font-body-md text-on-surface-variant">
            Each reading goes through simple rules, a recent-pattern check, a temperature-vs-humidity check, a combined check, and a pattern model. Those pieces add up to a score from 0 to 100. A higher score means we are more sure something looks wrong. It is not a probability. A weak model signal alone does not raise an alert.
          </p>
        </article>
        <article className="lg:col-span-5 bg-surface-card rounded-xl p-4 sm:p-space-lg shadow-sm">
          <div className="flex items-center gap-2 mb-space-md">
            <Icon name="info" className="text-secondary" />
            <h2 className="font-headline-md text-primary">Please note</h2>
          </div>
          <ul className="font-body-md text-on-surface-variant space-y-2">
            {notes.map((note) => (
              <li key={note} className="flex gap-2">
                <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-secondary shrink-0" />
                <span>{note}</span>
              </li>
            ))}
          </ul>
        </article>
      </section>

      <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-space-md">
        {steps.map((step, index) => (
          <article key={step.title} className="bg-surface-card rounded-xl p-4 sm:p-space-lg shadow-sm min-h-[148px]">
            <div className="flex items-center justify-between mb-space-md">
              <div className="h-9 w-9 rounded-lg bg-surface-container-low text-secondary flex items-center justify-center">
                <Icon name={step.icon} className="text-[20px]" />
              </div>
              <span className="font-label-numeric-sm text-on-surface-variant">{String(index + 1).padStart(2, "0")}</span>
            </div>
            <h3 className="font-headline-md text-primary">{step.title}</h3>
            <p className="font-body-sm text-on-surface-variant mt-1">{step.body}</p>
          </article>
        ))}
      </section>
    </div>
  );
}
