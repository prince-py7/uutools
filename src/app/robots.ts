import type { MetadataRoute } from "next";

const siteUrl =
  process.env.NEXT_PUBLIC_SITE_URL?.replace(/\/$/, "") ||
  "https://unitians.vercel.app";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: ["/", "/login", "/signup"],
      disallow: ["/admin", "/api/", "/messages", "/notifications", "/onboarding"],
    },
    sitemap: `${siteUrl}/sitemap.xml`,
  };
}
