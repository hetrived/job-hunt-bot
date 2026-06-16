/**
 * Cloudflare Worker: het-job-hunt
 * Acts as a trigger bridge — cron-job.org calls this via simple GET,
 * and this worker calls the GitHub Actions workflow_dispatch API with auth.
 *
 * Deployed at: het-job-hunt.htrivedi1107.workers.dev
 */
export default {
  async fetch(request, env, ctx) {
    const response = await fetch(
      "https://api.github.com/repos/hetrived/job-hunt-bot/actions/workflows/job_hunt.yml/dispatches",
      {
        method: "POST",
        headers: {
          "Authorization": `Bearer ${env.GITHUB_TOKEN}`,
          "Accept": "application/vnd.github.v3+json",
          "Content-Type": "application/json",
          "User-Agent": "het-job-hunt-worker/1.0"
        },
        body: JSON.stringify({ ref: "main" })
      }
    );
    return new Response("GitHub Actions triggered: " + response.status);
  }
}
