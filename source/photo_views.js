// Selected eye and aim positions for narrow spaces. Fitting an ordinary
// orbit by pulling back can put the camera inside the building opposite.
const lookout={
 '西三食堂':[-537.72,-407.72,12.88,-552.,-390.4,5.7],
 '西三宿舍':[-581.39,-501.91,3.47,-560.45,-502.53,3.05],
 '生活西区东门':[-471.86,-406.49,6.52,-523.04,-406.49,4.54],
 '教六天桥':[127.94,-154.31,9.28,95.8,-155.46,1.882],
 '广工通道南口':[127.62,-153.83,14.1,95.8,-155.31,1.4],
 '东一一楼入口':[200.52,-504.78,5.76,208.55,-512.37,4.18],
 '工大创谷':[223.12,67.5,11.88,218.63,29.44,8.62],
 '教六紫风铃花径':[168.21,-36.51,3.12,168.21,-55.42,2.896],
 '教学楼中央庭院':[220.81,-90.42,34.62,219.35,-101.7,3.14],
 '中轴白棚':[219.29,16.98,40.11,219.31,-23.59,3.39],
 '南门共享平台':[405.53,289.89,42.13,402.67,405.01,9.82],
 '湖西足球场':[-103.13,154.87,79.22,16.84,153.74,.18]
}
export function composeLocalView(view){
 const position=lookout[view.name]
 if(!position)return false
 const [x,z,y,a,b,h]=position
 const r=Math.hypot(x-a,z-b,y-h)
 Object.assign(view,{x:a,y:b,h,r,az:Math.atan2(x-a,z-b),el:Math.asin((y-h)/r)})
 return true
}
