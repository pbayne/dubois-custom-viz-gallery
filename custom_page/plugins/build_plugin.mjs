// build_plugin.mjs — bundle a d3 plugin/library for the AI/BI custom-page sandbox.
// Imports of d3 submodules the sandbox ALREADY ships are rewired to the page's own
// `d3` (require('d3') in the page), so there is ONE selection/transition prototype.
// Submodules the sandbox STRIPS (d3-geo, d3-random, d3-time, d3-timer, d3-ease,
// d3-dispatch, d3-polygon, d3-quadtree, d3-dsv, d3-brush, d3-fetch) are BUNDLED in.
// Output: an IIFE assigning globalThis-free `var LIB=` — inline it after `var d3=require('d3')`.
// usage: node build_plugin.mjs <entry.js> <out.js>
import * as esbuild from 'esbuild';
const AVAILABLE = new Set(['d3','d3-array','d3-axis','d3-chord','d3-color','d3-contour','d3-delaunay',
  'd3-drag','d3-force','d3-format','d3-hierarchy','d3-interpolate','d3-path','d3-scale',
  'd3-scale-chromatic','d3-selection','d3-shape','d3-time-format','d3-transition','d3-zoom']);
const shareD3 = { name:'share-sandbox-d3', setup(b){
  b.onResolve({filter:/^d3(-[a-z-]+)?$/}, a => AVAILABLE.has(a.path) ? {path:a.path, namespace:'sbx'} : undefined);
  b.onLoad({filter:/.*/, namespace:'sbx'}, () => ({contents:'module.exports = __SANDBOX_D3__;', loader:'js'}));
}};
const [,, entry, out] = process.argv;
await esbuild.build({entryPoints:[entry], bundle:true, format:'iife', globalName:'LIB', minify:true,
  platform:'browser', outfile:out, plugins:[shareD3], logLevel:'error', legalComments:'none'});
