"""Hard junctions near each test centre. Written from general local knowledge, NOT from DVSA test routes
(the DVSA does not publish routes). Each entry: (name, kind, why it is hard, how to handle it). kind picks the diagram:
r = roundabout, m = joining a fast road, x = traffic-light junction and right turns, b = bus lanes and busy high streets."""
J = {
 "bolton": [
  ("St Peter's Way (A666)", "m", "A fast dual carriageway that cuts through the town, with short slip roads and traffic changing lanes for the town centre exits.", "Build speed on the slip road, check the right mirror and blind spot early, and pick your gap before the slip road runs out. Move back left once you are past."),
  ("Beehive roundabout, Chorley New Road and De Havilland Way", "r", "A large, busy roundabout near Lostock and Horwich where the lane you need depends on your exit, and traffic approaches quickly.", "Read the lane markings on approach, not at the line. Stay in your lane all the way round and check the left mirror before you leave."),
  ("Crompton Way (A58)", "r", "The ring road has a run of roundabouts and junctions close together, with speed limits that change.", "Look for the limit signs after every junction. Plan one roundabout ahead so you are already in the correct lane."),
  ("Topp Way and St George's Road", "x", "Multi-lane traffic lights on the inner ring road, where lanes split for different directions shortly before the lights.", "Choose your lane from the overhead and road markings as early as you can. If you are in the wrong lane, follow it safely and let your instructor re-route you."),
  ("Trinity Street by the Interchange", "b", "Buses pulling out, taxis, bus lanes and a lot of pedestrians around the station.", "Keep your speed down, watch for bus indicators, and read each bus lane sign for its hours before you use the lane.")],
 "bury": [
  ("Bury Bridge (A58 Bolton Street and Crostons Road)", "x", "Several roads meet at lights beside the river, with lanes that divide for Bolton, Tottington and the town centre.", "Know your direction before you arrive, get into lane early, and watch for late lane changes from other drivers."),
  ("Angouleme Way (A58)", "m", "A wide, fast town-centre road with roundabouts and lights in quick succession.", "Keep to the limit, hold a steady lane, and use your mirrors before every change of speed."),
  ("Peel Way and Jubilee Way", "r", "Ring-road roundabouts with more than one lane on approach and heavy traffic at busy times.", "Left lane for left and usually straight ahead, right lane for right, unless the markings say otherwise. Signal left after the exit before yours."),
  ("Heap Bridge and M66 junction 2", "r", "A large junction where motorway traffic joins local traffic, with fast approaches.", "Slow early, pick the lane for your exit from the signs, and do not be pressured into a gap that is too small."),
  ("Manchester Road (A56)", "b", "A long main road with parked cars, side roads, crossings and changing limits through Whitefield and Prestwich.", "Scan well ahead for crossings and doors opening, and hold back from parked vehicles when traffic is coming.")],
 "cheetham-hill": [
  ("Cheetham Hill Road (A665)", "b", "A very busy high street: bus lanes, parked and double-parked vehicles, deliveries and pedestrians stepping out.", "Go slowly, leave room for doors, and check each bus lane sign. Expect vehicles to stop without warning."),
  ("Queens Road (A6010) junction", "x", "A wide set of lights on the ring road with several lanes each way and right-turn filters.", "Pick your lane early. Turning right, move forward to the waiting point and only go when you are sure oncoming traffic has stopped."),
  ("Bury Old Road and Middleton Road", "x", "Two main roads split at a busy junction, and it is easy to drift into the wrong one.", "Read the direction signs before the split and commit to your lane. Check mirrors before any lane change."),
  ("Rochdale Road (A664)", "b", "A fast, wide main road with bus lanes and many side roads and crossings.", "Keep checking your speed, look into every side road, and plan for crossings well ahead."),
  ("Middleton Road and M60 junction 19", "r", "A large junction by Heaton Park where motorway traffic meets local traffic.", "Slow down in good time, choose your lane from the signs, and keep in it all the way through.")],
 "chadderton": [
  ("Broadway (A663)", "m", "A fast dual carriageway with slip roads, lights and a limit that changes along its length.", "Match your speed to the road, keep left unless overtaking, and watch for the limit dropping before the lights."),
  ("Elk Mill roundabout", "r", "A big roundabout linking Broadway with the A627(M), with several lanes and fast traffic.", "Use the signs to choose a lane on approach and stay in it. Check the left mirror and signal before your exit."),
  ("Middleton Road (A669)", "b", "A busy main road through Chadderton with parked cars, crossings, shops and buses.", "Hold back where the road narrows, and give way when the obstruction is on your side."),
  ("Broadway and M60 junction 21", "r", "Motorway slip roads meet Broadway at lights, with lanes that peel off for the M60.", "Read the lane arrows early so you are not carried on to the motorway by mistake."),
  ("Hollinwood Avenue (A6104)", "x", "A wide road with speed cameras, lights and right turns across fast oncoming traffic.", "Keep to the limit, and when turning right wait for a clear, safe gap rather than a hopeful one.")],
 "rochdale": [
  ("Sudden junction (A58 and Edinburgh Way)", "x", "A large, busy crossroads where two main roads meet, with several lanes and filter lights.", "Choose your lane from the signs well before the lights and watch for the filter arrow that applies to you."),
  ("Kingsway (A664) and M62 junction 21", "r", "A fast approach to a big motorway junction, with lanes dividing for the M62 and Milnrow.", "Slow early, read the overhead signs, and stay in lane through the junction."),
  ("Townhead junction, St Mary's Gate", "x", "A complicated town-centre junction on the A58 with multiple lanes and directions.", "Know your exit in advance and follow the lane arrows painted on the road."),
  ("Queensway (A664)", "m", "A wide, fast road through an industrial area with lorries turning and changing limits.", "Give lorries room to turn, keep checking the limit, and leave a longer gap in the wet."),
  ("Drake Street and Oldham Road (A671)", "b", "Trams, buses and pedestrians near the town centre, with restrictions on some roads.", "Follow the signs for which vehicles may enter, never stop on tram tracks, and look both ways for trams.")],
 "sale": [
  ("Washway Road (A56)", "b", "A long, busy main road with bus lanes, crossings, parked cars and lots of side roads.", "Plan ahead for crossings and lights, check bus lane hours, and look into every side road."),
  ("M60 junction 7 and Chester Road", "r", "A large junction where the A56 meets the motorway, with several lanes and heavy traffic.", "Get into the correct lane early from the signs. Keep your position and check mirrors before each lane change."),
  ("Marsland Road and Brooklands roundabout", "r", "A busy roundabout near Brooklands station with traffic from several directions.", "Approach slowly, look right early, and keep going when it is clear rather than stopping every time."),
  ("Dane Road and Cross Street", "x", "A crossroads with right turns across the A56 and queues at busy times.", "Do not enter a box junction unless your exit is clear. When turning right, wait at the correct point for a safe gap."),
  ("Carrington Spur and M60 junction 8", "m", "A fast link road with a slip road and a limit that changes.", "Use the slip road to match the traffic speed and merge decisively into a safe gap.")],
 "west-didsbury": [
  ("Princess Road and Princess Parkway (A5103)", "m", "A fast dual carriageway into the city with multiple lanes, cameras and a limit that changes.", "Keep left unless overtaking, watch the limit signs closely, and leave a two-second gap, doubled in the rain."),
  ("Barlow Moor Road at Princess Road", "x", "A big set of lights where a busy local road crosses the dual carriageway.", "Pick your lane early. Turning right, wait for your filter and check for traffic jumping the lights."),
  ("Parrs Wood junction (Kingsway and Wilmslow Road)", "x", "Several main roads meet at lights with many lanes and a lot of traffic.", "Use the signs and road arrows to get in lane well before the junction, and follow your lane through."),
  ("Palatine Road", "b", "Parked cars on both sides, buses, cyclists and frequent meeting situations.", "Slow down, look well ahead for gaps to pull into, and give cyclists at least 1.5 metres."),
  ("Wilmslow Road through Didsbury village", "b", "A narrow, busy high street with crossings, buses stopping and people stepping out.", "Keep to a walking-friendly speed and be ready to stop at every crossing.")],
 "bredbury": [
  ("Bredbury roundabout and M60 junction 25", "r", "A large roundabout where the motorway meets the A560, with several lanes and fast traffic.", "Read the lane signs on approach, stay in your lane all the way round, and signal left after the exit before yours."),
  ("Portwood roundabout and M60 junction 27", "r", "A very busy, signal-controlled roundabout by the shops, with lanes that divide for several exits.", "Follow the lane arrows and the lights at each stage, and do not change lanes on the roundabout unless it is clearly safe."),
  ("Stockport Road West (A560)", "b", "A main road with parked cars, crossings, buses and side roads.", "Check your mirrors before slowing for hazards, and hold back where the road narrows."),
  ("Otterspool Road, Romiley", "m", "A hill with bends and a limit that changes, where speed builds up downhill.", "Use a lower gear on the way down, brake before the bends, and keep checking your speed."),
  ("Lower Bents Lane and George Lane", "x", "Residential junctions with poor views and parked cars close to the corners.", "Creep forward until you can see, look both ways twice, and go only when you are sure.")],
}
