# Greater Manchester area data for the learner pages (Wigan borough is left out on purpose).
# Every road and place here should be checked by someone who drives these streets. Edit freely, then run:
#   python3 tools/build_learner_site.py
# Test-centre numbers are NOT written here: they come from tools/data/dvsa_centres_gm.json (DVSA via GOV.UK).

# ---- test centres (the 8 open centres in the nine boroughs we cover) ----
# exact=True where the address is the DVSA-listed one; otherwise the position is the town it is in and distances are rounded.
CENTRES = {
    "bolton":        dict(name="Bolton", lat=53.5665, lon=-2.4195, addr="", borough="bolton"),
    "bury":          dict(name="Bury", lat=53.5975, lon=-2.2930, addr="", borough="bury"),
    "rochdale":      dict(name="Rochdale", lat=53.6100, lon=-2.1560, addr="", borough="rochdale"),
    "chadderton":    dict(name="Chadderton", lat=53.5330, lon=-2.1530, addr="", borough="oldham"),
    "cheetham-hill": dict(name="Cheetham Hill", lat=53.500897, lon=-2.242266, addr="Alderglen Road, Cheetham, Manchester, M8 0AL", borough="manchester"),
    "west-didsbury": dict(name="West Didsbury", lat=53.424688, lon=-2.258269, addr="Unit 11, Christie Park, West Didsbury, M21 7QY", borough="manchester"),
    "sale":          dict(name="Sale", lat=53.419437, lon=-2.320199, addr="36-38 Poplar Grove, Sale, M33 7ER", borough="trafford"),
    "bredbury":      dict(name="Bredbury", lat=53.428996, lon=-2.124032, addr="Lingard Lane, Bredbury, Stockport, SK6 2QT", borough="stockport"),
}

# ---- boroughs ----
BOROUGHS = {
    "manchester": dict(name="Manchester", blurb="The city itself: tram tracks, bus lanes and bus gates in the centre, long busy corridors like Wilmslow Road and Stockport Road, and calmer residential streets in the south.",
        learn="Manchester gives a learner everything in a small space. Lessons usually start on quiet residential streets, then build towards the main corridors, multi-lane junctions and the roads shared with trams and buses."),
    "salford": dict(name="Salford", blurb="From the tram-lined streets of Salford Quays to the East Lancashire Road and the towns of Eccles, Swinton, Worsley and Walkden.",
        learn="Salford mixes fast dual carriageways such as the East Lancashire Road with tight terraced streets and motorway junctions on the M60 and M602, so lane discipline and planning ahead get plenty of practice."),
    "trafford": dict(name="Trafford", blurb="Sale, Altrincham, Stretford, Urmston and Partington, tied together by the A56 and ringed by the M60.",
        learn="Trafford is a favourite with learners because the A56 gives steady main-road practice while Sale, Timperley and Urmston have wide residential roads for manoeuvres. The Sale test centre is in the borough."),
    "stockport": dict(name="Stockport", blurb="A hilly town centre, the A6 running through its middle, and suburbs from the Heatons to Marple, Bramhall and Cheadle.",
        learn="Stockport teaches hill starts better than anywhere nearby. Add the A6, the A34 roundabouts around Cheadle and the lanes towards Marple, and you cover most of what a test can ask."),
    "tameside": dict(name="Tameside", blurb="Ashton-under-Lyne, Hyde, Denton, Stalybridge, Dukinfield, Droylsden and Mossley on the east side of the city.",
        learn="Tameside has big roundabouts where the M60 and M67 meet local roads, trams running in the street through Droylsden and Audenshaw, and steep roads as you head towards Stalybridge and Mossley."),
    "oldham": dict(name="Oldham", blurb="A town built on hills, with Chadderton, Royton, Shaw, Failsworth and the Saddleworth villages around it.",
        learn="Oldham's hills make clutch control and hill starts part of nearly every lesson. Broadway and Oldham Way give faster dual-carriageway practice, and the Chadderton test centre is in the borough."),
    "rochdale": dict(name="Rochdale", blurb="Rochdale town, Middleton, Heywood, Littleborough and Milnrow, between the M62 and the Pennine hills.",
        learn="Rochdale offers a busy town centre with trams, quick access to the M62 and A627(M), and country roads towards Littleborough. The Rochdale test centre serves most of the borough."),
    "bury": dict(name="Bury", blurb="Bury town, Prestwich, Whitefield, Radcliffe, Ramsbottom and Tottington, running north from the M60 up the Irwell valley.",
        learn="Bury's ring road, the long A56 through Prestwich and Whitefield, and the hillier roads around Ramsbottom give a good spread of driving. The Bury test centre is in the town."),
    "bolton": dict(name="Bolton", blurb="Bolton town, Farnworth, Kearsley, Westhoughton, Horwich, Blackrod, Bromley Cross and Egerton.",
        learn="Bolton has a fast through-route in St Peter's Way, a ring of A58 dual carriageway, and moorland-edge roads to the north. The Bolton test centre is close to the town centre."),
}

# ---- towns ----
# roads: (road, what a learner practises there). spots: quieter places for early lessons. watch: one thing that catches learners out.
T = []
def town(slug, name, borough, pcs, lat, lon, feel, roads, spots, watch):
    T.append(dict(slug=slug, name=name, borough=borough, pcs=pcs, lat=lat, lon=lon, feel=feel, roads=roads, spots=spots, watch=watch))

# Manchester
town("manchester-city-centre", "Manchester city centre", "manchester", ["M1", "M2", "M3", "M4"], 53.4795, -2.2440,
     "the busiest driving in the region, packed into a couple of square miles",
     [("Deansgate", "Stop-start traffic, crossings every few metres and sections where general traffic is restricted, so reading signs early matters."),
      ("Mancunian Way", "An elevated urban motorway. Good for joining and leaving at speed and for choosing a lane well before the exit."),
      ("Great Ancoats Street", "A wide multi-lane road with large signalled junctions, used for lane discipline and positioning."),
      ("Oxford Road", "Home of the Oxford Road bus gate. You learn to spot bus-only restrictions before you are committed.")],
     ["The streets of Ancoats and New Islington outside rush hour", "Castlefield's quieter one-way streets"],
     "Tram tracks around Piccadilly Gardens and St Peter's Square, and bus gates that carry a fine if you drive through them.")
town("didsbury", "Didsbury", "manchester", ["M20"], 53.4170, -2.2310,
     "leafy suburban roads with a busy village centre and fast roads on its edges",
     [("Wilmslow Road", "Runs through Didsbury Village with shops, crossings, buses and parked cars. Good for patience and meeting traffic."),
      ("Kingsway (A34)", "A fast dual carriageway with large junctions. Used for speed control and lane changes."),
      ("Barlow Moor Road", "A long road with a cycle lane, bus stops and side roads, linking Didsbury to Chorlton."),
      ("Princess Road (A5103)", "A major route into the city. Builds confidence at bigger junctions and higher speeds.")],
     ["The residential roads off Fog Lane", "Quiet streets around Didsbury Park"],
     "Metrolink crossings and the school-run traffic that builds quickly in the village.")
town("chorlton", "Chorlton", "manchester", ["M21"], 53.4420, -2.2770,
     "a lively neighbourhood of terraced streets, cafes and cyclists",
     [("Barlow Moor Road", "Shops, crossings, a cycle lane and buses in a short distance. Excellent for observation."),
      ("Wilbraham Road", "A long, straight road through the centre of Chorlton with parked cars and many side roads."),
      ("Manchester Road", "Part of the Chorlton cycleway, so you learn to check for cyclists before every turn."),
      ("Edge Lane", "Links Chorlton to Stretford and the A56, with faster traffic and a tram bridge.")],
     ["The grid of streets around Beech Road outside busy times", "Chorltonville's quiet crescents"],
     "Cyclists on both sides and cars parked close to junctions, which hide your view when emerging.")
town("wythenshawe", "Wythenshawe", "manchester", ["M22", "M23", "M90"], 53.3920, -2.2640,
     "wide estate roads, big roundabouts and the airport on the doorstep",
     [("Simonsway", "A wide road with large roundabouts and a tram line beside it. Good for roundabout routine."),
      ("Altrincham Road (A560)", "A busy main road linking Baguley, Sharston and Gatley, with multi-lane junctions."),
      ("Princess Parkway", "Leads to the M56. Used for dual-carriageway driving and for slip roads."),
      ("Hollyhedge Road", "A long residential route with bus stops, crossings and tram crossings.")],
     ["The quiet avenues of Northenden and Baguley", "Estate roads around Wythenshawe Park"],
     "Airport-line trams crossing at junctions, and fast traffic joining from the M56.")
town("fallowfield-rusholme", "Fallowfield and Rusholme", "manchester", ["M14"], 53.4425, -2.2235,
     "student streets, the Curry Mile and one of the busiest bus corridors in Europe",
     [("Wilmslow Road", "Buses, bus lanes, taxis and pedestrians all the way through Rusholme and Fallowfield."),
      ("Princess Road (A5103)", "A wide, faster road on the western edge, for speed control and lane discipline."),
      ("Wilbraham Road", "A long route towards Chorlton with parked cars, junctions and cyclists."),
      ("Dickenson Road", "A busy local road with many side roads to emerge from.")],
     ["The wide roads of Victoria Park", "Side streets around Platt Fields outside school times"],
     "Pedestrians stepping out between parked cars on the Curry Mile, and cyclists on every main road.")
town("levenshulme-longsight", "Levenshulme and Longsight", "manchester", ["M19", "M12", "M13"], 53.4460, -2.1930,
     "terraced streets either side of the A6, with heavy traffic at most times of day",
     [("Stockport Road (A6)", "One of the busiest roads in Manchester: bus lanes, shops, crossings and constant side-road traffic."),
      ("Kingsway (A34)", "A fast dual carriageway on the western side, with big signalled junctions."),
      ("Slade Lane", "A residential through-route with parked cars and a railway bridge."),
      ("Mount Road", "Links Levenshulme to Gorton, with speed humps and junctions close together.")],
     ["The quieter roads around Cringle Park", "Residential streets off Albert Road"],
     "Narrow terraced streets with cars parked on both sides, where you must give way and judge gaps.")
town("cheetham-hill-crumpsall", "Cheetham Hill and Crumpsall", "manchester", ["M8"], 53.5080, -2.2410,
     "busy shopping streets and the roads around the Cheetham Hill test centre",
     [("Cheetham Hill Road (A665)", "A busy main road with shops, bus lanes and parked vehicles. Good for hazard awareness."),
      ("Bury Old Road", "A long route north towards Prestwich and Heaton Park, with tram crossings nearby."),
      ("Middleton Road (A576)", "A faster road with large junctions, used for lane discipline."),
      ("Crescent Road", "A residential route past North Manchester General Hospital, with crossings and buses.")],
     ["Residential roads in Higher Crumpsall", "Streets near Crumpsall Park"],
     "Double-parked delivery vehicles on Cheetham Hill Road, which force you to plan and wait.")
town("blackley-moston", "Blackley and Moston", "manchester", ["M9", "M40"], 53.5230, -2.2080,
     "hilly north Manchester streets between Rochdale Road and the M60",
     [("Rochdale Road (A664)", "A long main road with bus lanes and hills, good for gear choice and anticipation."),
      ("Victoria Avenue (A6104)", "A wide dual carriageway with roundabouts, linking to the M60."),
      ("Moston Lane", "A busy local shopping street with parked cars and crossings."),
      ("Hollinwood Avenue", "A faster road towards the M60 at Hollinwood.")],
     ["Residential roads around Boggart Hole Clough", "Estate roads in Charlestown"],
     "Steep side roads where you must hold the car on the clutch or handbrake before emerging.")
town("gorton-openshaw", "Gorton and Openshaw", "manchester", ["M18", "M11"], 53.4640, -2.1750,
     "east Manchester streets between two major roads into the city",
     [("Hyde Road (A57)", "A busy, wide main road with bus lanes and large junctions."),
      ("Ashton Old Road (A635)", "A long, straight route with many signalled junctions close together."),
      ("Alan Turing Way", "A dual carriageway past the Etihad Campus, with multi-lane junctions."),
      ("Mount Road", "A residential route with speed humps and parked cars.")],
     ["Residential streets around Debdale Park", "Quiet roads in Abbey Hey"],
     "Match-day and event traffic around the Etihad Stadium, which changes journey times sharply.")

# Salford
town("salford-quays", "Salford and Salford Quays", "salford", ["M5", "M6", "M50", "M7"], 53.4830, -2.2830,
     "city driving with trams in the street at the Quays and fast roads close by",
     [("Regent Road (A57)", "A wide, heavily used road with large junctions at the end of the M602."),
      ("Chapel Street (A6)", "A busy route into the city with bus lanes, cycle lanes and crossings."),
      ("Trafford Road", "Multi-lane road linking the Quays to Old Trafford, with several lane choices to make."),
      ("The Quays", "Trams run in the road around MediaCityUK, so you learn tram signals and track positioning.")],
     ["Residential streets in Weaste and Seedley", "Ordsall's quieter estate roads"],
     "Tram tracks at the Quays and lane markings on Regent Road that change close to junctions.")
town("eccles", "Eccles", "salford", ["M30"], 53.4830, -2.3390,
     "a traditional town centre with a tram terminus and the M602 alongside",
     [("Liverpool Road (A57)", "A long main road through Patricroft and Peel Green with shops and crossings."),
      ("Eccles New Road", "Trams share the road here. Good practice for driving beside and across tram tracks."),
      ("Barton Road", "Leads to the Barton Swing Bridge, which closes to traffic when ships pass."),
      ("Worsley Road", "A residential main road north towards Winton and Worsley.")],
     ["Residential streets in Monton", "Quiet roads in Ellesmere Park"],
     "The junctions around the M602 and M60, where lanes split quickly.")
town("swinton-pendlebury", "Swinton and Pendlebury", "salford", ["M27"], 53.5120, -2.3420,
     "suburban streets crossed by two of the fastest roads in Salford",
     [("East Lancashire Road (A580)", "A fast dual carriageway with large signalled junctions. Used for higher-speed driving."),
      ("Chorley Road (A6)", "The main road through Swinton with shops, buses and crossings."),
      ("Bolton Road (A666)", "A busy route through Pendlebury towards Kearsley."),
      ("Station Road", "A local road with parked cars and a railway bridge.")],
     ["Residential roads around Victoria Park in Swinton", "Estate roads in Wardley"],
     "Fast traffic on the East Lancashire Road when you are turning on or off it.")
town("worsley-walkden", "Worsley and Walkden", "salford", ["M28"], 53.5180, -2.3880,
     "village lanes in Worsley and a busy town centre in Walkden",
     [("Walkden Road (A575)", "Links Walkden to Worsley and the M60, with queues at busy times."),
      ("Manchester Road (A6)", "The main road through Walkden with shops and large junctions."),
      ("Worsley Road (A572)", "Runs through Worsley village past the Bridgewater Canal, with narrow sections."),
      ("East Lancashire Road (A580)", "Fast dual-carriageway practice with big junctions.")],
     ["Residential roads in Boothstown and Ellenbrook", "Quiet avenues off Chaddock Lane"],
     "The M60 junction at Worsley, where several roads and a motorway meet at one roundabout.")
town("irlam-cadishead", "Irlam and Cadishead", "salford", ["M44"], 53.4420, -2.4200,
     "two linked towns beside the Manchester Ship Canal",
     [("Liverpool Road", "The old main road through both towns: shops, parked cars, bus stops and crossings."),
      ("Cadishead Way (A57)", "A faster bypass with roundabouts, used for speed control and roundabout routine."),
      ("Fairhills Road", "A residential route with junctions and speed humps.")],
     ["Residential estates off Ferry Road", "Quiet roads around Irlam station outside commuter times"],
     "Lorries using the bypass roundabouts, which need extra room when turning.")
town("little-hulton", "Little Hulton", "salford", ["M38"], 53.5320, -2.4180,
     "estate roads on the A6 between Walkden and Bolton",
     [("Manchester Road (A6)", "The main road through the area with shops, buses and regular junctions."),
      ("Cleggs Lane", "A residential route with speed humps and parked cars."),
      ("Hilton Lane", "A longer local road with bends and changing speed limits.")],
     ["Estate roads off Kenyon Way", "Quieter streets around Peel Park"],
     "Speed-limit changes on the A6 as it leaves the built-up area towards the M61.")

# Trafford
town("sale", "Sale", "trafford", ["M33"], 53.4240, -2.3220,
     "wide suburban roads and the home of the Sale test centre",
     [("Washway Road (A56)", "The main road through Sale: multi-lane, busy, with large signalled junctions."),
      ("Marsland Road", "A long residential main road with crossings, mini-roundabouts and school traffic."),
      ("Northenden Road", "Runs from the town centre to Sale Moor, with shops and parked cars."),
      ("Dane Road", "Links to the M60 junction, where lane choice matters.")],
     ["Residential roads in Brooklands", "Quiet avenues around Walton Park"],
     "Mini-roundabouts close together, and Metrolink crossings beside the canal.")
town("altrincham", "Altrincham", "trafford", ["WA14", "WA15"], 53.3870, -2.3490,
     "a market town with a one-way centre, level crossings and country lanes nearby",
     [("Manchester Road (A56)", "A busy dual carriageway north to Sale with big junctions."),
      ("Stockport Road (A560)", "Runs through Timperley towards Baguley, with shops and crossings."),
      ("Dunham Road (A56)", "Heads towards the M56 with higher speeds and a large roundabout at Bowdon."),
      ("Hale Road", "A residential route into Hale village with parked cars and narrow sections.")],
     ["Wide residential roads in Timperley", "Quiet streets in Broadheath"],
     "The level crossings at Navigation Road and Deansgate Lane, shared by trains and trams.")
town("stretford-old-trafford", "Stretford and Old Trafford", "trafford", ["M32", "M16", "M17"], 53.4460, -2.3090,
     "the A56 corridor, two stadiums and the edge of Trafford Park",
     [("Chester Road (A56)", "A multi-lane main road with heavy traffic and large junctions, including the M60 junction."),
      ("Edge Lane", "Links Stretford to Chorlton, with a tram bridge and faster traffic."),
      ("Talbot Road", "A wide road past the cricket ground with a cycle lane and many junctions."),
      ("Barton Road", "A long residential main road towards Urmston.")],
     ["Residential streets around Longford Park", "Quiet roads in Gorse Hill"],
     "Match-day road closures and parking restrictions around Old Trafford.")
town("urmston-flixton", "Urmston and Flixton", "trafford", ["M41"], 53.4490, -2.3540,
     "suburban streets with a compact town centre, close to the M60 and the Trafford Centre",
     [("Crofts Bank Road", "The main road through Urmston town centre with shops, crossings and buses."),
      ("Flixton Road", "A long residential route with parked cars, mini-roundabouts and schools."),
      ("Church Road", "Runs through Flixton with bends and changing speed limits."),
      ("Barton Road", "Links to Stretford and the M60, with multi-lane junctions.")],
     ["Residential roads in Davyhulme", "Quiet streets around Flixton Park"],
     "Queues for the Trafford Centre, which change lane behaviour near the M60.")
town("partington-carrington", "Partington and Carrington", "trafford", ["M31"], 53.4190, -2.4270,
     "a small town reached by faster rural roads",
     [("Manchester Road (A6144)", "The road in and out, with national-speed-limit sections and bends."),
      ("Carrington Spur", "A fast link to the M60, for dual-carriageway and slip-road practice."),
      ("Warburton Lane", "A country road towards Warburton and its toll bridge, good for rural driving.")],
     ["Estate roads in Partington", "Quieter roads around Cross Lane"],
     "Lorries on Manchester Road and sharp bends on the country sections.")

# Stockport
town("stockport", "Stockport town centre", "stockport", ["SK1", "SK2", "SK3"], 53.4080, -2.1490,
     "a hilly town centre under the viaduct, with the A6 straight through it",
     [("Wellington Road (A6)", "A steep, busy main road with bus lanes and big junctions. Excellent for hill starts in traffic."),
      ("St Mary's Way", "A dual carriageway around the centre with multi-lane junctions."),
      ("Hempshaw Lane", "A residential through-route in Offerton with parked cars and schools."),
      ("Buxton Road (A6)", "Continues south through Heaviley and Great Moor with shops and crossings.")],
     ["Residential roads in Davenport", "Quieter streets in Cale Green"],
     "Steep hills where you must stop and move off again without rolling back.")
town("heatons-reddish", "The Heatons and Reddish", "stockport", ["SK4", "SK5"], 53.4260, -2.1750,
     "Victorian suburbs between Stockport and the Manchester border",
     [("Wellington Road North (A6)", "A wide, busy road with bus lanes towards Levenshulme."),
      ("Didsbury Road", "Runs through Heaton Mersey and Heaton Norris with bends, hills and crossings."),
      ("Heaton Moor Road", "A local centre with shops, cafes and parked cars."),
      ("Reddish Road", "The main road through Reddish with buses, shops and many side roads.")],
     ["Wide residential avenues in Heaton Moor", "Quiet streets in North Reddish"],
     "Cars parked on both sides of Heaton Moor Road, leaving room for one vehicle at a time.")
town("bredbury-romiley-marple", "Bredbury, Romiley and Marple", "stockport", ["SK6"], 53.4130, -2.0900,
     "the home of the Bredbury test centre, with hills and canal bridges towards Marple",
     [("Stockport Road", "The main road through Bredbury and on to Marple, with shops, hills and changing limits."),
      ("Compstall Road", "A winding road through Romiley with narrow points and a steep descent."),
      ("Otterspool Road", "A narrow road with a river bridge, good for meeting traffic."),
      ("Ashton Road", "Links Bredbury to the M60 junction and its large roundabout.")],
     ["Residential estates in Woodley", "Quieter roads in Marple Bridge outside busy times"],
     "Narrow canal bridges around Marple where only one direction can cross at a time.")
town("hazel-grove-bramhall", "Hazel Grove and Bramhall", "stockport", ["SK7"], 53.3750, -2.1300,
     "suburbs on the A6 with a fast relief road and leafy residential streets",
     [("London Road (A6)", "The long, busy main road through Hazel Grove with shops and bus lanes."),
      ("Macclesfield Road (A523)", "A faster road south with higher speed limits."),
      ("Bramhall Lane South", "Runs into Bramhall village with crossings, roundabouts and parked cars."),
      ("The A555", "A dual-carriageway relief road, used for joining at speed and for large roundabouts.")],
     ["Wide roads on the Bramhall estates", "Residential streets off Chester Road"],
     "The speed change between the A555 and the 30 mph roads that meet it.")
town("cheadle-cheadle-hulme", "Cheadle and Cheadle Hulme", "stockport", ["SK8"], 53.3830, -2.2050,
     "two busy village centres either side of the A34",
     [("The A34 (Kingsway)", "A fast dual carriageway with very large roundabouts near Cheadle Royal."),
      ("Cheadle High Street", "A narrow, busy centre with crossings, buses and parked cars."),
      ("Station Road", "Runs through Cheadle Hulme under the railway, with shops and tight junctions."),
      ("Wilmslow Road", "Links Cheadle to Heald Green and Handforth with changing limits.")],
     ["Residential roads in Heald Green", "Quiet avenues in Gatley"],
     "Lane choice on the A34 roundabouts, where the wrong lane takes you onto the motorway.")

# Tameside
town("ashton-under-lyne", "Ashton-under-Lyne", "tameside", ["OL6", "OL7"], 53.4890, -2.0950,
     "a market town with a bypass, a tram terminus and the M60 beside it",
     [("Park Parade (A635)", "A fast bypass around the town centre with multi-lane junctions."),
      ("Oldham Road (A627)", "A long, climbing main road north towards Oldham."),
      ("Stamford Street", "A town-centre road with shops, crossings and buses."),
      ("Manchester Road", "Runs west through Guide Bridge with tram tracks towards Audenshaw.")],
     ["Residential roads in Hurst", "Quieter streets in Waterloo"],
     "The large roundabout where the M60 meets the town, with several lanes and exits.")
town("hyde", "Hyde", "tameside", ["SK14"], 53.4510, -2.0790,
     "a hillside town at the end of the M67",
     [("Market Street", "The main road through the centre with shops, crossings and buses."),
      ("Mottram Road (A57)", "Climbs east towards Mottram with higher speeds and bends."),
      ("Stockport Road (A560)", "Runs through Gee Cross with hills and narrow sections."),
      ("Dowson Road", "A residential main road with schools and parked cars.")],
     ["Residential roads in Newton", "Estate roads in Godley"],
     "The M67 roundabout, and steep hills in Gee Cross that test your clutch control.")
town("denton-audenshaw", "Denton and Audenshaw", "tameside", ["M34"], 53.4560, -2.1150,
     "two towns either side of the M60, with one of the area's biggest roundabouts",
     [("Hyde Road and Manchester Road (A57)", "The main road through Denton with shops, bus lanes and Crown Point junction."),
      ("Stockport Road (A6017)", "Runs south from Crown Point with crossings and side roads."),
      ("Audenshaw Road", "Runs past the reservoirs with changing limits and tram tracks nearby."),
      ("Denton Island", "The large roundabout where the M60 and M67 meet. Used for lane discipline once you are ready.")],
     ["Residential roads in Haughton Green", "Quiet streets in Dane Bank"],
     "Crown Point junction, where four busy roads meet and lanes must be chosen early.")
town("stalybridge-dukinfield", "Stalybridge and Dukinfield", "tameside", ["SK15", "SK16"], 53.4840, -2.0580,
     "valley towns with steep roads on both sides",
     [("Mottram Road", "Climbs out of Stalybridge with bends and higher speeds."),
      ("Huddersfield Road", "Runs north-east through Millbrook with hills and narrow points."),
      ("King Street", "The main road through Dukinfield with shops and parked cars."),
      ("Wakefield Road", "A busy route north towards Mossley.")],
     ["Residential roads in Dukinfield near the park", "Estate roads in Carrbrook outside school times"],
     "Hill starts on steep residential streets, often with a car parked close behind.")
town("droylsden", "Droylsden", "tameside", ["M43"], 53.4800, -2.1450,
     "a compact town where trams run down the main road",
     [("Manchester Road and Ashton Road", "Trams share the road through the centre, so you practise tram signals and track positioning."),
      ("Market Street", "A busy local road with shops, crossings and buses."),
      ("Fairfield Road", "A residential route with speed humps and parked cars."),
      ("Edge Lane", "A longer road with junctions and changing limits.")],
     ["Residential streets in Fairfield", "Quiet roads around Sunnybank Park"],
     "Tram stops in the middle of the road, where passengers cross in front of you.")
town("mossley", "Mossley", "tameside", ["OL5"], 53.5150, -2.0400,
     "a small hill town on the edge of the Pennines",
     [("Manchester Road and Stamford Road", "The main route through the valley with bends and narrow sections."),
      ("Stockport Road", "A steep climb through Top Mossley, ideal for hill starts."),
      ("Micklehurst Road", "A narrower road with parked cars and tight passing places.")],
     ["Residential roads in Micklehurst", "Quieter streets in Bottom Mossley"],
     "Very steep streets where gear choice on the way down matters as much as on the way up.")

# Oldham
town("oldham", "Oldham town centre", "oldham", ["OL1", "OL4", "OL8"], 53.5410, -2.1120,
     "a hilltop town with a ring road, trams through the centre and steep streets all round",
     [("Oldham Way (A62)", "A fast dual carriageway around the centre with large roundabouts."),
      ("Manchester Road (A62)", "A long main road down to Hollinwood with bus lanes and shops."),
      ("Ripponden Road (A672)", "Climbs out towards the moors with higher speeds."),
      ("Union Street", "Trams run through the town centre here, so tram awareness is part of the lesson.")],
     ["Residential roads in Coppice", "Estate roads in Fitton Hill outside busy times"],
     "Hill starts at traffic lights, and tram tracks when the road is wet.")
town("chadderton", "Chadderton", "oldham", ["OL9"], 53.5450, -2.1480,
     "the home of the Chadderton test centre, with Broadway running through it",
     [("Broadway (A663)", "A fast dual carriageway with large signalled junctions and the M60 at its end."),
      ("Middleton Road (A669)", "The main road through the centre with shops, crossings and buses."),
      ("Burnley Lane", "A residential main road with parked cars and schools."),
      ("Foxdenton Lane", "A quieter road with bends and changing limits.")],
     ["Residential roads around Chadderton Hall Park", "Estate roads in Firwood Park"],
     "Speed on Broadway: it feels like a motorway but the limits change.")
town("royton-shaw", "Royton and Shaw", "oldham", ["OL2"], 53.5700, -2.1100,
     "two towns north of Oldham with hills and a quick link to the motorway",
     [("Rochdale Road (A671)", "The main road through Royton with shops, crossings and a steady climb."),
      ("Shaw Road", "Links the two towns with bends and junctions."),
      ("Milnrow Road", "Runs through Shaw towards the M62 with changing limits."),
      ("Oldham Road", "A busy route into Oldham with bus stops and side roads.")],
     ["Residential estates in High Crompton", "Quieter roads around Royton Park"],
     "Narrow terraced streets in Shaw with cars parked on both sides.")
town("failsworth", "Failsworth", "oldham", ["M35"], 53.5100, -2.1580,
     "a town along the A62 between Manchester and Oldham",
     [("Oldham Road (A62)", "A long, busy main road with bus lanes, shops and frequent junctions."),
      ("Broadway (A663)", "A faster road north to Chadderton and the M60."),
      ("Ashton Road", "Runs east and west through residential streets with schools and crossings.")],
     ["Residential roads around Lower Memorial Park", "Quiet streets in Woodhouses"],
     "Bus lanes on Oldham Road with set operating times you must read as you drive.")
town("saddleworth", "Saddleworth", "oldham", ["OL3"], 53.5500, -2.0100,
     "Pennine villages including Uppermill, Delph, Greenfield and Diggle",
     [("High Street, Uppermill", "A narrow village centre with parked cars, crossings and visitors."),
      ("Huddersfield Road (A62)", "A higher-speed road climbing towards Standedge."),
      ("Oldham Road (A669)", "Links Greenfield and Grasscroft to Oldham with bends and hills.")],
     ["Quieter lanes around Dobcross outside busy times", "Residential roads in Greenfield"],
     "National-speed-limit country roads where the safe speed is well below the limit.")

# Rochdale
town("rochdale", "Rochdale town centre", "rochdale", ["OL11", "OL12", "OL16"], 53.6170, -2.1560,
     "a busy town centre with trams, a ring of A-roads and the M62 close by",
     [("Manchester Road (A58)", "A long main road south-west with shops, buses and large junctions."),
      ("Oldham Road (A671)", "Climbs south-east with bus stops and side roads."),
      ("Edinburgh Way and Kingsway (A664)", "Faster roads with roundabouts leading to the motorway."),
      ("Drake Street", "Trams run in the street here, into the town centre.")],
     ["Residential roads in Bamford", "Estate roads in Norden"],
     "The A627(M) junction, where local traffic and motorway traffic mix.")
town("middleton", "Middleton", "rochdale", ["M24"], 53.5510, -2.1990,
     "a town between Manchester and Rochdale, close to two motorways",
     [("Manchester New Road (A664)", "A wide main road south towards Blackley with bus lanes."),
      ("Oldham Road (A669)", "Runs east towards Chadderton with shops and crossings."),
      ("Long Street", "The older town-centre road with a hill, buses and parked cars."),
      ("Heywood Old Road", "A longer road north with bends and changing limits.")],
     ["Residential roads in Alkrington", "Estate roads in Langley outside school times"],
     "The roundabouts near the M60, where exits come quickly.")
town("heywood", "Heywood", "rochdale", ["OL10"], 53.5930, -2.2190,
     "a market town between Bury and Rochdale",
     [("York Street and Bury Street (A58)", "The main road through the centre with shops, crossings and queues."),
      ("Middleton Road", "Runs south to the M62 with higher speeds and a large roundabout."),
      ("Pilsworth Road", "Leads to the distribution park and the M66, with lorries and roundabouts.")],
     ["Residential roads in Hopwood", "Quieter streets around Queens Park"],
     "Heavy lorries around the distribution parks, which need space at roundabouts.")
town("littleborough-milnrow", "Littleborough and Milnrow", "rochdale", ["OL15"], 53.6440, -2.0980,
     "Pennine-edge towns with hills, a lake and a motorway junction",
     [("Halifax Road (A58)", "Runs from Rochdale through Littleborough and climbs towards Blackstone Edge."),
      ("Todmorden Road", "A valley road with bends and narrow sections."),
      ("Hollingworth Road", "Leads to Hollingworth Lake, busy with visitors on fine days."),
      ("Elizabethan Way, Milnrow", "A faster link to the M62 with roundabouts.")],
     ["Residential roads in Smithy Bridge", "Estate roads in Newhey"],
     "Moorland roads where weather and visibility change quickly.")

# Bury
town("bury", "Bury town centre", "bury", ["BL9", "BL8"], 53.5930, -2.2970,
     "a market town with a ring road, a tram terminus and its own test centre",
     [("Peel Way and Angouleme Way", "The ring road around the centre, with multi-lane junctions and roundabouts."),
      ("Manchester Road (A56)", "A long main road south towards Whitefield with shops and crossings."),
      ("Rochdale Road (A58)", "Heads east to the M66 junction with higher speeds."),
      ("Walmersley Road (A56)", "Climbs north with parked cars, buses and many side roads.")],
     ["Residential roads in Elton", "Estate roads in Unsworth"],
     "The M66 junction roundabout, where lane discipline is essential.")
town("prestwich", "Prestwich", "bury", ["M25"], 53.5330, -2.2840,
     "a busy village centre on the A56 with Heaton Park on one side",
     [("Bury New Road (A56)", "The main road through Prestwich with shops, crossings, buses and heavy traffic."),
      ("Bury Old Road", "Runs along Heaton Park with tram crossings and bus stops."),
      ("Scholes Lane", "Links the two main roads with a hill and signalled junctions."),
      ("Sheepfoot Lane", "A road beside Heaton Park, busy when events are on.")],
     ["Residential roads around St Mary's Park", "Quiet streets in Sedgley Park"],
     "The M60 junction at the top of the village, where queues form in the left lane.")
town("whitefield", "Whitefield", "bury", ["M45"], 53.5520, -2.2990,
     "a suburb between Prestwich and Bury, next to three motorways",
     [("Bury New Road (A56)", "A wide main road with shops, bus stops and large junctions."),
      ("Higher Lane", "Runs towards Besses o' th' Barn and the tram bridge."),
      ("Stand Lane", "Drops down to Radcliffe with a hill and narrow sections.")],
     ["Residential roads in Stand", "Estate roads in Hillock outside school times"],
     "Traffic for the M60, M62 and M66, which all meet at Simister just to the east.")
town("radcliffe", "Radcliffe", "bury", ["M26"], 53.5610, -2.3260,
     "a town on the River Irwell between Bury and Bolton",
     [("Pilkington Way", "A faster road around the centre with roundabouts."),
      ("Bolton Road", "Runs west towards Little Lever with hills and parked cars."),
      ("Bury Road", "Links Radcliffe to Bury with shops and crossings."),
      ("Ainsworth Road", "A residential route north with bends and changing limits.")],
     ["Residential roads near Close Park", "Estate roads in Stoneclough Rise"],
     "Narrow bridges over the river and canal, where you may need to give way.")
town("ramsbottom-tottington", "Ramsbottom and Tottington", "bury", ["BL0"], 53.6480, -2.3170,
     "hillside towns at the top of the borough, below Peel Tower",
     [("Bolton Street and Bolton Road West", "The main road through Ramsbottom with a steep hill, shops and a level crossing nearby."),
      ("Manchester Road (A56)", "Runs south through Summerseat towards Bury with higher speeds."),
      ("Market Street, Tottington", "A village centre with parked cars and narrow points.")],
     ["Residential roads in Holcombe Brook", "Quieter streets in Greenmount"],
     "Steep, narrow roads up to Holcombe, and visitors' cars parked through Ramsbottom at weekends.")

# Bolton
town("bolton-town", "Bolton town centre", "bolton", ["BL1", "BL2", "BL3"], 53.5780, -2.4290,
     "a large town with a fast through-road, a ring of dual carriageway and its own test centre",
     [("St Peter's Way (A666)", "A fast dual carriageway through the town. Used for joining, leaving and lane changes at speed."),
      ("Chorley New Road (A673)", "A long, wide road west through Heaton with schools, crossings and side roads."),
      ("Crompton Way and Moss Bank Way (A58)", "The northern ring road with large roundabouts and signalled junctions."),
      ("Deane Road", "A busy route south-west with shops, bus stops and parked cars."),
      ("Tonge Moor Road", "Runs north-east with a steady hill and frequent junctions.")],
     ["Residential roads in Heaton", "Estate roads in Harwood and Breightmet outside school times"],
     "The speed difference between St Peter's Way and the town-centre streets it feeds.")
town("farnworth-kearsley", "Farnworth and Kearsley", "bolton", ["BL4"], 53.5470, -2.3960,
     "two towns south of Bolton beside the A666 and M61",
     [("Market Street, Farnworth", "The town-centre road with shops, crossings and buses."),
      ("Bolton Road and Manchester Road", "The older main route through Kearsley with parked cars and a hill."),
      ("Long Causeway", "A residential main road with speed humps and schools."),
      ("Kearsley roundabout", "A large junction with the A666, for roundabout practice once you are ready.")],
     ["Residential roads in New Bury", "Quiet streets around Farnworth Park"],
     "Fast traffic leaving the A666 at Kearsley, which arrives quicker than it looks.")
town("westhoughton", "Westhoughton", "bolton", ["BL5"], 53.5490, -2.5230,
     "a growing town on the A6 west of Bolton",
     [("Market Street", "A narrow centre with shops, crossings and parked cars."),
      ("Manchester Road (A6)", "A long main road east towards Chequerbent with changing limits."),
      ("Wigan Road (A58)", "A faster road west with bends and higher speeds."),
      ("Chequerbent roundabout", "Where the A6 and A58 meet near the M61: a large, busy roundabout.")],
     ["Residential estates in Daisy Hill", "Newer estate roads off Bolton Road"],
     "Queues at Chequerbent, where patience and correct lane choice matter.")
town("horwich-blackrod", "Horwich and Blackrod", "bolton", ["BL6"], 53.5990, -2.5400,
     "towns below Rivington Pike, next to the stadium and the Middlebrook retail park",
     [("Chorley New Road (A673)", "The long main road through Horwich with shops, crossings and roundabouts."),
      ("Lee Lane", "The older centre of Horwich with parked cars and narrow points."),
      ("De Havilland Way", "A dual carriageway past the stadium to the M61, with big roundabouts."),
      ("The A6 at Blackrod", "A faster road with higher speed limits and long bends.")],
     ["Residential roads in Lostock", "Estate roads off Crown Lane"],
     "Retail-park traffic at Middlebrook, and match-day queues around the stadium.")
town("bromley-cross-egerton", "Bromley Cross and Egerton", "bolton", ["BL7"], 53.6140, -2.4110,
     "villages on the northern edge of Bolton where the town meets the moors",
     [("Darwen Road", "The main road through Bromley Cross with shops, a level crossing and parked cars."),
      ("Blackburn Road (A666)", "Climbs through Egerton with bends and higher speeds further out."),
      ("Chapeltown Road", "A country road towards Turton with narrow sections and national-speed-limit stretches.")],
     ["Residential roads around Bromley Cross station outside commuter times", "Estate roads in Dunscar"],
     "Country bends where you cannot see far ahead, so speed must come down before the corner.")

TOWNS = {t["slug"]: t for t in T}

# ---- which towns a postcode district belongs to (for the coverage answer). Districts not listed here are not covered. ----
EXTRA_AREA = {"M15": ("Hulme and Castlefield", "manchester")}
NOT_COVERED_NOTE = {"WN": "Wigan", "M29": "Tyldesley", "M46": "Atherton", "WA3": "Golborne and Lowton"}

# ---- prices (the same as DriveSQ; change here when DriveSQ's prices change) ----
PRICES = dict(hour=35, block10=350, block10_new=330, block10_nhs=320, int_hour=40, int10=380, int20=770, int30=1160, int40=1550, min_hours=2)

PHONE_TEL = "+447352932003"
PHONE_SHOW = "07352 932003"
WHATSAPP = "447352932003"
DRIVESQ = "https://www.drivesq.co.uk/"
DRIVESQ_REVIEWS = "https://www.drivesq.co.uk/#reviews"
DRIVESQ_RESOURCES = "https://www.drivesq.co.uk/free-learner-driver-resources.html"
DRIVESQ_PRIVACY = "https://www.drivesq.co.uk/privacy.html"
APP_STORE = "https://apps.apple.com/gb/app/id6840467373"
DRIVESQ_TERMS = "https://www.drivesq.co.uk/terms.html"
