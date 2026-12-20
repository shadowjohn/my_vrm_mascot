export const HAYAMA = Object.freeze({
  schemaVersion: 1, profileId: 'comic-q-v1', characterId: 'comic-hayama',
  height: 100, faceWidth: 100, build: 100, spikes: 100,
  hair: '#49362c', jacket: '#365e9f',
});
// Maximum sole clearance (fraction of scalp height) treated as contact in standardRun.
function actor(id, name, height, hair, jacket, contactHeight = .058) {
  const defaults = Object.freeze({...HAYAMA,characterId:'comic-'+id,hair,jacket,
    ...(id === 'zhengwei' ? {camera:'hold'} : {})});
  return Object.freeze({id,name,height,defaults,contactHeight,headScale:1,modelFile:id+'.vrm',metaName:'四格'+name});
}
export const CAST = Object.freeze([
  actor('hayama','羽山',1,HAYAMA.hair,HAYAMA.jacket),
  actor('xiaohei','小黑',.97,'#49454b','#383639'),
  actor('xiaomin','小閔',.98,'#503d33','#93b89e'),
  actor('damin','大閔',1.01,'#49362d','#efb44f'),
  actor('mswei','魏小姐',.99,'#713849','#6d3659',.050),
  actor('abao','阿寶',.98,'#aaaab7','#273449',.045),
  actor('second','二世',.81,'#493b36','#3f7070',.040),
  actor('second-one','二世之一',.81,'#493b36','#f5be47',.040),
  actor('zhengwei','正偉',1,'#415941','#a24935'),
  actor('xiaomi','小咪',159/170,'#a9713f','#f5f2ec',.070),
]);
export const TALL_CAST = Object.freeze(CAST.map(({id,name,height,defaults}) => {
  const heads = ['mswei','xiaomi'].includes(id) ? 6 : ['second','second-one'].includes(id) ? 5.5 : 7;
  // Match TallShape's scalp-to-chin distance before fitting the taller body.
  const headScale = 1/((id === 'xiaomin' ? .383 : .392)*heads);
  return Object.freeze({
    id,name,height,heads,style:'tall',headScale,
    modelFile:id+'-tall.vrm',metaName:'四格'+name+'・'+heads+'頭身',
    defaults:Object.freeze({...defaults,profileId:'comic-tall-v1'}),
  });
}));
export function comicActor(query) {
  const params = new URLSearchParams(query);
  const cast = params.get('style') === 'tall' ? TALL_CAST : CAST;
  const id = params.get('actor');
  return cast.find(item => item.id === id);
}
export const BOUNDS = Object.freeze({
  height: [85, 118], faceWidth: [85, 115], build: [82, 124], spikes: [65, 130],
});
export function comicRecipe(raw = {}, profile = CAST[0]) {
  raw = raw ?? {};
  const out = {...profile.defaults};
  if (out.camera && ['hold','strap','off'].includes(raw.camera)) out.camera = raw.camera;
  for (const [key, [lo, hi]] of Object.entries(BOUNDS)) {
    if (Number.isFinite(raw[key])) out[key] = Math.round(Math.max(lo, Math.min(hi, raw[key])));
  }
  for (const key of ['hair', 'jacket']) {
    if (typeof raw[key] === 'string' && /^#[0-9a-f]{6}$/i.test(raw[key])) out[key] = raw[key].toLowerCase();
  }
  return out;
}

// Keep existing local looks accessible without changing the active character pool.
const keyFor = profile => 'formi.'+profile.defaults.profileId+'.'+profile.id;
export function readComicRecipe(profile, storage) {
  try {
    const raw = JSON.parse((storage ?? globalThis.localStorage).getItem(keyFor(profile)));
    return comicRecipe(raw,profile);
  } catch {
    return comicRecipe(null,profile);
  }
}

export function saveComicRecipe(profile, recipe, storage) {
  (storage ?? globalThis.localStorage).setItem(keyFor(profile), JSON.stringify(comicRecipe(recipe,profile)));
}
export const readHayamaRecipe = storage => readComicRecipe(CAST[0],storage);
export const saveHayamaRecipe = (recipe,storage) => saveComicRecipe(CAST[0],recipe,storage);
