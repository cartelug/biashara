// The six ads. Each scene is one bar of music. v = clip in clips/ (see clips.json), p = the company's own photo, pos = crop focus.
// k = the line that gets the colour block.
export const ADS = {
 'b-xmas': { scenes: [
  { v: 'xmas-family', h: ['Merry', 'Christmas!'], k: 1 },
  { v: 'xmas-meal', h: ['Enjoy the day', 'with your family.'], k: 1 },
  { v: 'shop-owner', h: ['Need money', 'in January?'], k: 1 },
  { p: 'team-group', pos: '50% 40%', h: ['Talk to', 'Biashara.'], k: 1 },
  { v: 'market', h: ['Loans from', 'UGX 1 million', 'to 50 million.'], k: 1 } ] },
 'b-box': { scenes: [
  { v: 'gifts', h: ['Happy', 'Boxing Day!'], k: 1 },
  { v: 'family-rest', h: ['Rest today.', 'You worked hard.'], k: 0 },
  { v: 'planning', h: ['Then plan', 'for January.'], k: 1 },
  { v: 'school', h: ['School fees.', 'Stock. A car.'], k: 0 },
  { p: 'colleagues-office', pos: '50% 35%', h: ['We can help', 'with a loan.'], k: 1 } ] },
 'b-ny': { scenes: [
  { v: 'fireworks', h: ['Happy New Year', '2027!'], k: 1 },
  { v: 'school', h: ['School fees', 'to pay?'], k: 1 },
  { v: 'shop-owner', h: ['Stock to buy', 'for your shop?'], k: 1 },
  { p: 'team-group', pos: '50% 40%', h: ['Get a loan', 'from Biashara.'], k: 1 },
  { v: 'phone', h: ['Applying', 'is free.'], k: 1 } ] },
 'c-xmas': { scenes: [
  { v: 'xmas-family', h: ['Merry', 'Christmas!'], k: 1 },
  { v: 'travel', h: ['Going away', 'for the holiday?'], k: 1 },
  { v: 'house-night', h: ['Who is watching', 'your home?'], k: 1 },
  { p: 'team-deployment', pos: '45% 40%', h: ['We are.', 'Day and night.'], k: 0 },
  { v: 'cctv', h: ['Our control room', 'never closes.'], k: 1 } ] },
 'c-box': { scenes: [
  { v: 'gifts', h: ['Happy', 'Boxing Day!'], k: 1 },
  { v: 'shopping', h: ['Busy shop?', 'Full house?'], k: 0 },
  { p: 'hero-officer', pos: '50% 22%', h: ['We guard', 'the gate.'], k: 1 },
  { v: 'cctv', h: ['We watch', 'the cameras.'], k: 1 },
  { v: 'family-rest', h: ['You enjoy', 'the day.'], k: 1 } ] },
 'c-ny': { scenes: [
  { v: 'fireworks', h: ['Happy New Year', '2027!'], k: 1 },
  { v: 'city', h: ['Start the year', 'safe.'], k: 1 },
  { p: 'team-deployment', pos: '45% 40%', h: ['Trained guards.'], k: 0 },
  { v: 'cctv', h: ['Alarms and', 'cameras.'], k: 1 },
  { p: 'cash-management', pos: '35% 40%', h: ['Safe cash', 'transport.'], k: 1 } ] } };
export const BRAND = {
 b: { call: 'Call or WhatsApp', phone: '+256 702 634 848', phone2: '+256 392 960 002', web: 'biasharafinance.com', mail: 'inquiries@biasharafinance.com',
  place: ['Conrad Plaza, Plot 24/25', 'Entebbe Road, Kampala'], hours: 'Mon to Fri, 8 am to 4 pm', list: ['School fees loans', 'Salary loans', 'Business loans', 'Asset loans'],
  terms: 'UGX 1M to 50M. 2.8% interest per month, up to 6 months. Other charges may apply. Loans depend on assessment and approval.' },
 c: { call: 'Call us any time', phone: '+256 772 634 848', phone2: '+256 780 424 498', web: 'ctaker10@gmail.com', mail: '',
  place: ['Conrad Plaza, 2nd Floor', 'Kampala'], hours: 'Open 24 hours, 7 days', list: ['Security guards', 'Alarms and response', 'Cash transport', 'Fire safety'], terms: '' } };
