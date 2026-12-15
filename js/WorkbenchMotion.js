export function workbenchPoseId(value) {
  const text = String(value ?? '');
  return /^[1-9]\d*$/.test(text) && Number.isSafeInteger(Number(text)) ? text : '';
}

export async function loadWorkbenchMotion(id, baseUrl, fetcher = fetch) {
  if (!workbenchPoseId(id)) throw new Error('動作編號無效');
  const base = new URL(baseUrl);
  const api = new URL('api/pose-db/items/' + id, base);
  const res = await fetcher(api, { redirect: 'error' });
  if (!res.ok) throw new Error('找不到指定動作（HTTP ' + res.status + '）');
  const { item } = await res.json();
  if (String(item?.id) !== String(id) || !item.pose_json_path) throw new Error('這筆動作沒有可播放的 Pose JSON');
  const path = item.pose_json_path.replaceAll('#', '%23');
  const url = new URL(path, base);
  if (url.origin !== base.origin || !/^https?:$/.test(url.protocol) || !url.pathname.toLowerCase().endsWith('.json')) {
    throw new Error('動作必須是本機的 Pose JSON');
  }
  const file = await fetcher(url, { redirect: 'error' });
  if (!file.ok) throw new Error('找不到動作檔（HTTP ' + file.status + '）');
  const animationData = await file.json();
  if (!Object.values(animationData?.bones ?? {}).some(keys => Array.isArray(keys) && keys.length > 0)) {
    throw new Error('動作檔沒有骨架影格');
  }
  return { title: item.title || '#' + id, animationData };
}
