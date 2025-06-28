## CDN e Edge Computing

Para máxima performance global, recomenda-se o uso de CDN para assets estáticos e edge functions para autenticação e cache.

### Exemplo: AWS CloudFront
- Configure o bucket S3 como origem dos assets do build (`build/` ou `dist/`).
- Ative compressão (gzip/brotli) e cache control headers.
- Configure invalidation automática após deploy.

### Exemplo: Cloudflare
- Aponte o domínio para Cloudflare.
- Ative cache de assets estáticos e minificação.
- Use Workers para autenticação JWT e cache dinâmico.

### Headers recomendados
```
Cache-Control: public, max-age=31536000, immutable
Content-Encoding: gzip
```

### Edge Functions
- Use AWS Lambda@Edge ou Cloudflare Workers para autenticação, logging e cache de API. 