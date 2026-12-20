import assert from 'node:assert/strict';
import { CAST, TALL_CAST, HAYAMA, comicRecipe, comicActor, readComicRecipe, saveComicRecipe } from '../js/ComicCharacterRecipe.js';
assert.deepEqual(comicRecipe(null),HAYAMA);
const variant=comicRecipe({height:150,faceWidth:20,build:110,spikes:117.7,hair:'#FFAABB',jacket:'url(bad)',characterId:'wrong'});
assert.equal(variant.height,118);
assert.equal(variant.faceWidth,85);
assert.equal(variant.build,110);
assert.equal(variant.spikes,118);
assert.equal(variant.hair,'#ffaabb');
assert.equal(variant.jacket,HAYAMA.jacket);
assert.equal(variant.characterId,HAYAMA.characterId);
assert.deepEqual(comicRecipe(JSON.parse(JSON.stringify(variant))),variant);
const saved = new Map();
const store = {getItem:key=>saved.get(key),setItem:(key,value)=>saved.set(key,value)};
for (const [i,actor] of CAST.entries()) {
  assert.equal(comicActor('?actor='+actor.id),actor);
  assert.deepEqual(readComicRecipe(actor,store),actor.defaults);
  saveComicRecipe(actor,{...HAYAMA,height:101+i},store);
}
assert.equal(saved.size,CAST.length);
assert.ok(saved.has('formi.comic-q-v1.hayama'));
assert.deepEqual(TALL_CAST.map(actor=>actor.heads),[7,7,7,7,6,7,5.5,5.5,7,6]);
for (const [i,actor] of TALL_CAST.entries()) {
  const q=CAST[i];
  assert.equal(actor.id,q.id);
  assert.equal(actor.height,q.height);
  assert.equal(actor.style,'tall');
  assert.equal(actor.modelFile,q.id+'-tall.vrm');
  assert.equal(actor.metaName,'四格'+q.name+'・'+actor.heads+'頭身');
  assert.equal(comicActor('?actor='+q.id+'&style=tall'),actor);
  assert.equal(comicActor('?actor='+q.id+'&style=q'),q);
  assert.deepEqual(readComicRecipe(actor,store),actor.defaults);
  saveComicRecipe(actor,{height:90+i},store);
  assert.equal(readComicRecipe(actor,store).height,90+i);
  assert.ok(saved.has('formi.comic-tall-v1.'+actor.id));
}
assert.equal(saved.size,CAST.length+TALL_CAST.length);
assert.deepEqual(CAST.slice(4).map(({id,name,height})=>[id,name,height]),[
  ['mswei','魏小姐',.99],['abao','阿寶',.98],['second','二世',.81],['second-one','二世之一',.81],
  ['zhengwei','正偉',1],['xiaomi','小咪',159/170],
]);
const xiaomi = comicActor('?actor=xiaomi');
assert.equal(xiaomi.modelFile,'xiaomi.vrm');
assert.equal(xiaomi.defaults.hair,'#a9713f');
assert.equal(xiaomi.defaults.jacket,'#f5f2ec');
assert.equal(xiaomi.contactHeight,.05);
assert.equal(readComicRecipe(xiaomi,store).height,110);
assert.equal(readComicRecipe(comicActor('?actor=xiaomi&style=tall'),store).height,99);
assert.equal(comicRecipe({tablet:true,camera:'hold'},xiaomi).tablet,undefined);
assert.equal(comicRecipe({tablet:true,camera:'hold'},xiaomi).camera,undefined);
const photographer = comicActor('?actor=zhengwei');
const long = comicActor('?actor=zhengwei&style=tall');
assert.equal(comicRecipe({camera:'off'}).camera,undefined);
assert.equal(comicRecipe({camera:'bad'},photographer).camera,'hold');
saveComicRecipe(photographer,{...readComicRecipe(photographer,store),camera:'off'},store);
saveComicRecipe(long,{camera:'strap'},store);
assert.equal(readComicRecipe(photographer,store).camera,'off');
assert.equal(readComicRecipe(long,store).camera,'strap');
for (const [i,actor] of CAST.entries()) {
  const recipe = readComicRecipe(actor,store);
  assert.equal(recipe.characterId,'comic-'+actor.id);
  assert.equal(recipe.height,101+i);
}
assert.equal(comicActor('?actor=../hayama'),undefined);
assert.equal(comicActor('?actor=constructor'),undefined);
assert.equal(comicActor('?actor=../mswei&style=tall'),undefined);
assert.equal(comicActor('?style=tall'),undefined);
console.log('PASS comic character recipe defaults, ranges and save round-trip');
