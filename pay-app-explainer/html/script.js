// Every word on the caption track. Timing is computed from reading length (see timeline()).
// A string is a plain caption. {t, d} is a term card: the jargon word, then what it means.
// To fit a voiceover later, give a phrase an explicit `dur`.
export const CHAPTERS = [
  { title: 'How subs get paid', bg: '#E9F0FA', p: [
    'One wrong number on this form…',
    '…can freeze $50,000 to $300,000 for up to 60 days.',
    'Here’s why. Every big building job has one company in charge.',
    { t: 'General contractor (GC)', d: 'The company that runs the whole building job.' },
    'It hires specialists for the wiring, the plumbing, the roof.',
    { t: 'Subcontractor (sub)', d: 'A specialist company the GC hires. Subs are who this product is for.' },
    'Subs get paid once a month, and they have to ask for it.',
    { t: 'Pay app', d: 'Short for payment application: the monthly request for money.' },
    { t: 'G702 and G703', d: 'The standard U.S. pay app forms, from the American Institute of Architects (AIA). G702 is the summary. G703 is the detail, line by line.' },
  ]},
  { title: 'Follow one line', bg: '#F4F6FA', p: [
    'Let’s follow one line of the bill: wiring, priced at $100,000.',
    { t: 'Schedule of values', d: 'The job’s full price list, split into lines.' },
    '$45,000 was billed in earlier months.',
    '$15,000 is this month’s work.',
    { t: 'Stored materials', d: '$5,000 of parts, bought and delivered but not installed yet.' },
    'Add them up: $65,000. The line is 65% done.',
    'But the GC doesn’t pay all of it yet.',
    { t: 'Retainage', d: 'A slice of the money the GC holds back until the job is finished.' },
    { t: 'Step-down', d: 'The slice shrinks as work gets done. Here: 10%, then 5% once the line is half done.' },
    '65% is past halfway, so the GC should hold 5%. That’s $3,250.',
    'Leave it at 10% and the GC holds $6,500. That’s $3,250 of the sub’s cash, stuck.',
  ]},
  { title: 'More ways to get rejected', bg: '#FBECEA', p: [
    'That was one trap. There are more.',
    { t: 'Roll-forward', d: 'Last month’s totals must carry into this month exactly.' },
    { t: 'Change order', d: 'Extra work added after the price was agreed. It only counts once it’s signed.' },
    { t: 'Lien', d: 'A legal claim on the building, for when someone isn’t paid.' },
    { t: 'Lien waiver', d: 'A signed form that gives up that claim.' },
    { t: 'Conditional waiver', d: '“Only once this payment arrives.” Goes with this month’s bill.' },
    { t: 'Unconditional waiver', d: '“We’ve been paid.” Covers last month’s payment.' },
    'Mix them up, and the bill bounces.',
    'Every GC has its own rules, and its own website to upload to.',
    { t: 'Controller', d: 'The person who runs a company’s accounts. Today, they check all of this by hand.' },
  ]},
  { title: 'The AI apprentice', bg: '#E2F3F0', p: [
    'This product is an AI apprentice that does the checking.',
    'Step 1: teach it. Record one 5-minute screen video of how you check a GC’s bills.',
    { t: 'Rulebook', d: 'That GC’s rules, written out by the AI from your video. You can edit them.' },
    'Step 2: test it on old bills, where the right answers are already known.',
    { t: 'Backtest', d: 'A trial run on past work. The pass mark is 99%.' },
    'Step 3: review. The source and the form sit side by side.',
    'Mistakes get flagged, with the reason in plain English.',
    'A person fixes or approves each one, and it learns from every correction.',
    'Step 4: export. The finished packet, ready to upload.',
  ]},
  { title: 'Under the hood', bg: '#0B1B3A', dark: true, p: [
    'Two things split the work.',
    'Ordinary code does all the math, so the AI never guesses a sum.',
    'The AI only reads: emails, scans, invoices.',
    { t: 'Open-weight model', d: 'An AI model anyone can download and run. Small ones are cheap, so they do most of the reading.' },
    { t: 'Confidence score', d: 'How sure the AI is about what it just read.' },
    'Under 90%? Only that page goes up to a bigger model, or to a person.',
    'Every correction becomes training data.',
    { t: 'LoRA', d: 'A small add-on that tunes a model to one customer, without rebuilding it.' },
    { t: 'Moat', d: 'An advantage that’s hard to copy. Here, it’s all those corrections.' },
  ]},
  { title: 'The 52-day plan', bg: '#0F52BA', dark: true, p: [
    'The plan: 52 days, from January 1 to February 22.',
    'By January 8: a working demo.',
    'From January 9: contact 250 to 300 subs. Offer each a free backtest in 48 hours.',
    { t: 'Kill gate', d: 'A date to stop if it isn’t working. By January 17, 2 to 3 subs must send real files.' },
    'January 20 to 25: the monthly billing rush. Check live bills.',
    { t: 'Paid pilot', d: 'A small paid trial: $500 to $1,500 a month, closed by February 12.' },
    { t: 'Y Combinator (YC)', d: 'A startup investor. Apply February 21, one day early.' },
    { end: true, dur: 5 },   // end card: the chapter draws the whole frame, no caption
  ]},
];
const words = s => s.split(/\s+/).length;
export function timeline() {
  let T = 0;
  return CHAPTERS.map((c, i) => {
    let t = i ? 0.55 : 0.15; const P = [];
    c.p.forEach(p => {
      const d = p.dur ?? (typeof p === 'string' ? Math.max(2.1, 0.75 + 0.27 * words(p)) : 1.0 + 0.27 * words(p.t + ' ' + p.d));
      P.push({ a: t, b: t + d, p }); t += d;
    });
    const o = { ...c, i, start: T, dur: t, P }; T += t; return o;
  });
}
