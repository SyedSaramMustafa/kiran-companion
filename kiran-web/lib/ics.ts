// Generates a real calendar reminder (.ics) for next month's awareness check,
// so the Monthly Companion becomes tangible — she leaves with a reminder set.

export function downloadMonthlyReminder(days = 30) {
  const now = new Date();
  const due = new Date(now.getTime() + days * 24 * 60 * 60 * 1000);

  const pad = (n: number) => String(n).padStart(2, "0");
  const dateOnly = `${due.getFullYear()}${pad(due.getMonth() + 1)}${pad(due.getDate())}`;
  const stamp = now.toISOString().replace(/[-:]/g, "").split(".")[0] + "Z";
  const uid = `kiran-${now.getTime()}@kiran-companion`;

  const ics = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Kiran//Breast Awareness Reminder//EN",
    "CALSCALE:GREGORIAN",
    "BEGIN:VEVENT",
    `UID:${uid}`,
    `DTSTAMP:${stamp}`,
    `DTSTART;VALUE=DATE:${dateOnly}`,
    "SUMMARY:Kiran — monthly breast awareness check",
    "DESCRIPTION:A few quiet, private minutes to know your body. Open Kiran to do your check together.",
    "END:VEVENT",
    "END:VCALENDAR",
  ].join("\r\n");

  const blob = new Blob([ics], { type: "text/calendar;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "kiran-reminder.ics";
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
