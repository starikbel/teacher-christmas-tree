// Keep one browser origin for wallets, shares, and all site data.
export default {
  fetch(request) {
    const url = new URL(request.url);
    url.protocol = 'https:';
    url.hostname = 'elka2027.xyz';
    url.port = '';
    return Response.redirect(url.toString(), 308);
  }
};
