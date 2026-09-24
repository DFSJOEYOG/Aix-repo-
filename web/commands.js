/* Small intent parser for the tools that actually run in this browser. */
(function(root){
function parseCommand(text){
 const value=String(text||'').toLowerCase().trim().replace(/[.!?]+$/,'').replace(/\s+/g,' ');
 if(/\b(?:enhance|upscale|make|convert|turn|export|render)\b/.test(value)&&/\b(?:4k|3840|hd|high definition|1920)\b/.test(value))return {tool:'enhance',target:/\b(?:4k|3840)\b/.test(value)?3840:1920};
 if(/^(?:enhance|upscale)(?: (?:to )?(hd|4k))?$/.test(value))return {tool:'enhance',target:value.includes('4k')?3840:1920};
 const remove=value.match(/\b(?:remove|erase|delete|heal)\b(?:\s+(?:the|this|that|a|an))?\s+(.+)/);
 if(remove)return {tool:'remove',subject:remove[1].trim()};
 const colors={red:'#b82d3d',blue:'#315dbd',purple:'#8143aa',pink:'#db76ac',brown:'#76513c',blonde:'#d8b877',black:'#292323',green:'#3e9165'};
 const hair=value.match(/(?:hair|recolor|colour|color|change.*color|change.*colour)/);
 if(hair){const named=Object.keys(colors).find(c=>new RegExp('\\b'+c+'\\b').test(value));return named?{tool:'color',color:colors[named]}:{tool:'color',needsColor:true};}
 const crop=value.match(/\bcrop\b.*\b(square|1:1|4:3|3:4|16:9|9:16)\b/);if(crop)return {tool:'crop',ratio:crop[1]==='square'?'1:1':crop[1]};
 const resize=value.match(/\b(?:resize|enlarge|shrink)\b(?:\s+(?:to|image|photo|it|down|up))*\s+(\d{2,4})(?:\s*px)?\b/);if(resize&&Number(resize[1])>=64&&Number(resize[1])<=3840)return {tool:'resize',edge:Number(resize[1])};
 if(/\b(?:brighten|brighter|lighten)\b/.test(value))return {tool:'tone',brightness:1.15};
 if(/\b(?:black and white|grayscale|greyscale|desaturate)\b/.test(value))return {tool:'tone',saturation:0};
 return null;
}
root.parseCommand=parseCommand;if(typeof module!=='undefined')module.exports={parseCommand};
})(typeof window==='undefined'?globalThis:window);
