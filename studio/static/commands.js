/* Deliberately limited command parser: no claim of model understanding. */
(function(root){
function parseCommand(text){
 const value=String(text||'').toLowerCase().trim().replace(/[.!?]+$/,'').replace(/\s+/g,' ');
 if(/^(?:please )?(?:enhance|upscale|make|convert|export)(?: (?:this|it|the|photo|image|to|in))* (?:4k|3840|hd|1920)(?: please)?$/.test(value))return {tool:'enhance',target:/\b(?:4k|3840)\b/.test(value)?3840:1920};
 if(/^(?:enhance|upscale)(?: (?:to )?(hd|4k))?$/.test(value))return {tool:'enhance',target:value.includes('4k')?3840:1920};
 if(/^(?:crop )(square|1:1|4:3|3:4|16:9|9:16)$/.test(value))return {tool:'crop',ratio:value.split(' ')[1]==='square'?'1:1':value.split(' ')[1]};
 const resize=value.match(/^resize(?: to)? (\d{2,4})(?: ?px)?$/);if(resize&&Number(resize[1])>=64&&Number(resize[1])<=3840)return {tool:'resize',edge:Number(resize[1])};
 const colors={red:'#b82d3d',blue:'#315dbd',purple:'#8143aa',pink:'#db76ac',brown:'#76513c',blonde:'#d8b877',black:'#292323',green:'#3e9165'};
 const color=value.match(/^(?:hair|color|change hair(?: color)? to) (red|blue|purple|pink|brown|blonde|black|green)$/);if(color)return {tool:'color',color:colors[color[1]]};
 if(/^(?:please )?(?:change|recolor)(?: my| the| this)? hair(?: colou?r)?$/.test(value))return {tool:'color',needsColor:true};
 if(value==='brighten'||value==='brighter')return {tool:'tone',brightness:1.15};
 if(value==='black and white')return {tool:'tone',saturation:0};
 return null;
}
root.parseCommand=parseCommand;if(typeof module!=='undefined')module.exports={parseCommand};
})(typeof window==='undefined'?globalThis:window);
