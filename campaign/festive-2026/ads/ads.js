// The six ads. Each scene is one bar of music. v = clip (see clips.json), p = the company's own photo, pos = crop focus, cr = on-screen credit.
// k = the line that gets the colour block.
const UG = 'Kampala video: Uganda Stock Footage Hub, CC BY';
export const ADS = {
 'b-xmas': { scenes: [
  { v: 'gifts-tree', h: ['Merry', 'Christmas!'], k: 1 },
  { v: 'baking', h: ['Enjoy the day', 'with your family.'], k: 1 },
  { v: 'school-pack', pos: '10% 50%', h: ['Need money', 'in January?'], k: 1 },
  { p: 'team-group', pos: '50% 40%', h: ['Talk to', 'Biashara.'], k: 1 },
  { v: 'dusk', cr: UG, h: ['Loans from', 'UGX 1 million', 'to 50 million.'], k: 1 } ] },
 'b-box': { scenes: [
  { v: 'gifts', h: ['Happy', 'Boxing Day!'], k: 1 },
  { v: 'father-son', h: ['Rest today.', 'You worked hard.'], k: 0 },
  { v: 'phone', h: ['Then plan', 'for January.'], k: 1 },
  { v: 'school-bag', h: ['School fees.', 'Stock. A car.'], k: 0 },
  { p: 'colleagues-office', pos: '50% 35%', h: ['We can help', 'with a loan.'], k: 1 } ] },
 'b-ny': { scenes: [
  { v: 'fireworks', h: ['Happy New Year', '2027!'], k: 1 },
  { v: 'school-hair', pos: '20% 50%', h: ['School fees', 'to pay?'], k: 1 },
  { v: 'dusk', cr: UG, h: ['Stock to buy', 'for your shop?'], k: 1 },
  { p: 'team-group', pos: '50% 40%', h: ['Get a loan', 'from Biashara.'], k: 1 },
  { v: 'phone', h: ['Applying', 'is free.'], k: 1 } ] },
 'c-xmas': { scenes: [
  { v: 'gifts-tree', h: ['Merry', 'Christmas!'], k: 1 },
  { v: 'road', cr: UG, h: ['Going away', 'for the holiday?'], k: 1 },
  { v: 'lock-night', h: ['Who is watching', 'your home?'], k: 1 },
  { p: 'team-deployment', pos: '45% 40%', org: '45% 0%', h: ['We are.', 'Day and night.'], k: 0 },
  { v: 'cctv', pos: '0% 50%', h: ['Our control room', 'never closes.'], k: 1 } ] },
 'c-box': { scenes: [
  { v: 'gifts', h: ['Happy', 'Boxing Day!'], k: 1 },
  { v: 'dusk', cr: UG, h: ['Busy shop?', 'Full house?'], k: 0 },
  { p: 'hero-officer', pos: '50% 0%', org: '50% 0%', h: ['We guard', 'the gate.'], k: 1 },
  { v: 'cctv', pos: '0% 50%', h: ['We watch', 'the cameras.'], k: 1 },
  { v: 'family-sofa', h: ['You enjoy', 'the day.'], k: 1 } ] },
 'c-ny': { scenes: [
  { v: 'fireworks', h: ['Happy New Year', '2027!'], k: 1 },
  { v: 'city', cr: UG, h: ['Start the year', 'safe.'], k: 1 },
  { p: 'team-deployment', pos: '45% 40%', org: '45% 0%', h: ['Trained guards.'], k: 0 },
  { v: 'cctv', pos: '0% 50%', h: ['Alarms and', 'cameras.'], k: 1 },
  { p: 'commissioning', pos: '50% 0%', org: '50% 0%', h: ['Ready', 'for 2027.'], k: 1 } ] } };
export const BRAND = {
 b: { call: 'Call or WhatsApp', phone: '+256 702 634 848', phone2: '+256 392 960 002', web: 'biasharafinance.com', mail: 'inquiries@biasharafinance.com',
  place: ['Conrad Plaza, Plot 24/25', 'Entebbe Road, Kampala'], hours: 'Mon to Fri, 8 am to 4 pm', list: ['School fees loans', 'Salary loans', 'Business loans', 'Asset loans'],
  terms: 'UGX 1M to 50M. 2.8% interest per month, up to 6 months. Other charges may apply. Loans depend on assessment and approval.' },
 c: { call: 'Call us any time', phone: '+256 772 634 848', phone2: '+256 780 424 498', web: 'ctaker10@gmail.com', mail: '',
  place: ['Conrad Plaza, 2nd Floor', 'Kampala'], hours: 'Open 24 hours, 7 days', list: ['Security guards', 'Alarms and response', 'Cash transport', 'Fire safety'], terms: '', line: 'Security guards. Alarms and response. Cash transport. Fire safety.' } };
