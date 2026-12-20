// Tidak ada modul crypto Node di browser. Hash ini hanya dipakai sebagai penanda, bukan untuk keamanan.
export function createHash(){let s='';return{update(x){s+=x;return this},digest(){let a=5381,b=52711;for(let i=0;i<s.length;i++){a=a*33^s.charCodeAt(i);b=b*31^s.charCodeAt(i)}return(a>>>0).toString(16).padStart(8,'0')+(b>>>0).toString(16).padStart(8,'0')}}}
export function randomBytes(n){return crypto.getRandomValues(new Uint8Array(n))}
export const randomUUID=()=>crypto.randomUUID();
export const webcrypto=globalThis.crypto;
export default {createHash,randomBytes,randomUUID,webcrypto};
