// Hands the page its Google Maps key from the Netlify environment variable GOOGLE_MAPS_KEY,
// so the key is not stored in the repository and visitors never have to paste one.
export default async () =>
  new Response(JSON.stringify({ googleMapsKey: process.env.GOOGLE_MAPS_KEY || '' }), {
    headers: { 'content-type': 'application/json', 'cache-control': 'no-store' },
  });

export const config = { path: '/api/config' };
