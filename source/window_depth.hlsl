// Shared by the material editor and the high desktop web tier.
// East, south, up. Positive texture V is down. The parallax is evaluated
// only within real glass, never on the porcelain surround or the kick plate.
float3 normalYard = normalize(PaneNormal);
float facing = dot(Viewer,normalYard);
float weight = (1.0 - smoothstep(32.0,78.0,Metres)) * smoothstep(.105,.47,facing);
if (weight < .001 || abs(normalYard.z) > .39) return float4(Tint,1.0);

float2 uv = frac(BayUV * float2(4.0,Style < .5 ? 2.0 : 1.0));
float2 boundLo = Style < .5 ? float2(.009,.012) : (Style < 1.5 ? float2(.053,.114) : float2(.34,.108));
float2 boundHi = Style < .5 ? float2(.991,.988) : (Style < 1.5 ? float2(.99,.754) : float2(.85,.659));
float2 edge = min(uv-boundLo,boundHi-uv);
weight *= smoothstep(.002,.024,min(edge.x,edge.y));
// Apply the same colour loss as the blue-green coating on the real glass.
if(weight < .001) return float4(Tint,1.0);
float3 along = normalize(float3(-normalYard.y,normalYard.x,0.0));
float2 ray = float2(-dot(Viewer,along), Viewer.z)/max(.12,facing);
ray.y *= (Style < .5) ? .98 : ((Style < 1.5) ? .858 : 1.16);
float phase = frac(floor(BayUV.x*4.0)*.61803 + floor(BayUV.y*(Style<.5 ? 2.0 : 1.0))*.237 + .418);
// Whole room, including the wall below the window. A single view ray
// intersects all six planes, so adjoining panes reveal the very same room.
float back = .87+.51*phase;
float2 limits = (step(float2(0.0,0.0),ray)-uv)*sign(ray)/max(abs(ray),float2(.0001,.0001));
if(abs(ray.x)<.0001)limits.x=4.0;
if(abs(ray.y)<.0001)limits.y=4.0;
float hit = min(back,min(limits.x,limits.y));
float2 endUV = clamp(uv + ray*hit,float2(0.0,0.0),float2(1.0,1.0));
float transition = .005 + Metres*.00063;
float side = 1.0-smoothstep(.0,.031,limits.x-hit);
float across = lerp(endUV.x,hit/back,side);
float panel = smoothstep(.032,.053,abs(frac(across*3.0)-.5));
float wall = .74 + .14*panel + .09*side;
float baseTrim = smoothstep(.812,.849,endUV.y);
wall *= 1.0-.44*baseTrim;
float fall = 1.0-.34*hit/back;
float3 inside = float3(.095,.098,.091)*wall*fall;
inside *= 1.0-.23*smoothstep(.86,1.0,abs(2.0*across-1.0));
float upper = 1.0-smoothstep(0.0,.022,limits.y-hit);
if (upper > .001){
    float seam = smoothstep(.05,.091,abs(frac(7.0*hit)-.5));
    float3 overhead = float3(.081,.09,.097)*(.6+.4*seam);
    float strips = (1.0-smoothstep(.009,.009+transition,abs(frac(hit*2.15+.16)-.55)*.46)) *
                   (1.0-smoothstep(.269,.302,abs(endUV.x-.51)));
    overhead += strips*float3(.45,.432,.374);
    float3 floorShade = float3(.045,.039,.035)*(.7+.3*seam);
    inside = lerp(inside,endUV.y<.5 ? overhead : floorShade,upper);
}
// A second, shallower plane for the bookcase, cabinet recesses and desks.
// Avoid hard aliased lines as one approaches the distance fade.
float shelfZ=.54+.19*phase;
float2 shelfUV=uv+ray*shelfZ;
float shelf=smoothstep(.0,.018,hit-shelfZ) * smoothstep(.07,.093,shelfUV.x) *
            (1.0-smoothstep(.64+.21*phase,.67+.21*phase,shelfUV.x));
float lip=abs(frac(6.0*shelfUV.y+.36)-.5);
float stile=abs(frac(4.0*shelfUV.x)-.5);
float reveal=smoothstep(.07,.09+transition*2.0,min(lip,stile));
float rowLight=frac(floor(shelfUV.x*4.0)*.48+floor(shelfUV.y*6.0)*.63+phase);
float3 recess=lerp(float3(.079,.056,.029),float3(.021,.025,.034)*(.65+rowLight),reveal);
float topLine = Style>1.5 ? .332 : .569;
inside=lerp(inside,recess,shelf*smoothstep(topLine,topLine+.018,shelfUV.y));
float2 deskUV=uv+ray*.284;
float desk=smoothstep(.28,.31,hit)*(1.0-smoothstep(.011,.026,abs(deskUV.y-.749)))*
           (1.0-smoothstep(.294,.314,abs(deskUV.x-.485)));
inside=lerp(inside,float3(.096,.084,.075),desk);
float glazing = clamp(.57 * weight,0.0,.8);
float3 diffused=inside*float3(.761,.895,.98);
float transmit=clamp(.53+dot(diffused,float3(2.3,4.7,2.0)),.63,1.91);
return float4(lerp(Tint,Tint*.58+diffused,glazing),lerp(1.0,transmit,weight));
