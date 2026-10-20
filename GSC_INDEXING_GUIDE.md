# Guide: Indexing Product Pages in Google Search Console

Follow these steps to ensure your newly updated product pages are crawled and indexed by Google.

### Prerequisites
- You must have a **Google Search Console (GSC)** account.
- Your website must be verified in GSC (DNS record or meta tag verification).
- You should have an XML sitemap (`sitemap.xml`) generated and reachable by search engines.

---

### Step 1: URL Inspection
1.  Log in to your [Google Search Console](https://search.google.com/search-console/) dashboard.
2.  Select your property (website) from the top-left dropdown.
3.  Copy the URL of the product page you want to index (e.g., `https://nepaltechguard.com/product/1/windows-11-pro-retail-key`).
4.  Paste this URL into the **"Inspect any URL in..."** search bar at the very top of the screen and press **Enter**.

### Step 2: Request Indexing
1.  GSC will analyze the URL. If it says *"URL is not on Google,"* it means it isn't indexed.
2.  Click the **"Request Indexing"** button.
3.  Google will run a live test to check if the page can be indexed. Wait for the confirmation message: *"Indexing requested."*
4.  Repeat this for all 5 product pages.

### Step 3: Update and Submit Sitemaps
Even if you request individual indexing, you should ensure your sitemap is updated so Google discovers these pages automatically in the future.
1.  Ensure your `sitemap.xml` file contains the URLs of the new product pages.
2.  In GSC, click on **"Sitemaps"** in the left-hand sidebar.
3.  Under **"Add a new sitemap,"** enter the path (usually `sitemap.xml`).
4.  Click **"Submit."**
5.  Check the "Status" column to ensure it says *"Success."*

### Step 4: Verification
- Indexing is not instantaneous; it can take anywhere from a few hours to several days.
- To verify if it worked, wait 24–48 hours and then perform a Google search for: `site:yourdomain.com/product/1/windows-11-pro-retail-key`
- If the result appears, the page is indexed.

### Pro-Tip: Improve Indexing Speed
- **Internal Linking:** Ensure these new product pages are linked from your `Home.jsx` (the "Featured products" section) or your `Category.jsx` pages. Google finds new content faster when it's easily reachable via navigation links.
- **Structured Data:** The current code already uses `SEO` components that generate `Schema.org` (JSON-LD) product markup. This significantly helps Google understand the page content as a product, increasing the chances of rich snippets in search results.
