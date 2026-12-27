"""Read one complete review thread using the authenticated gh CLI."""
import json
import subprocess
import sys

QUERY = """
query($id: ID!, $after: String) {
  node(id: $id) {
    ... on PullRequestReviewThread {
      id isResolved isOutdated path line
      pullRequest { url headRefOid }
      comments(first: 100, after: $after) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id url body createdAt updatedAt author { login } viewerDidAuthor
          replyTo { id } state publishedAt
          pullRequestReview { id state submittedAt }
        }
      }
    }
  }
}
"""


def read_thread(thread_id):
    args = ["gh", "api", "graphql", "-f", "query=" + QUERY, "-f", "id=" + thread_id]
    result = None
    comments = []
    seen = set()
    page = []
    while True:
        response = json.loads(subprocess.check_output(args + page))
        node = response["data"]["node"]
        if response.get("errors") or not node or node.get("id") != thread_id:
            raise ValueError("Missing or invalid thread")
        batch = node.pop("comments")
        if result is not None and result != node:
            raise ValueError("Thread or PR head changed during pagination")
        result = node
        comments.extend(batch["nodes"])
        info = batch["pageInfo"]
        if not info["hasNextPage"]:
            break
        cursor = info["endCursor"]
        if not cursor or cursor in seen:
            raise ValueError("Invalid pagination cursor")
        seen.add(cursor)
        page = ["-f", "after=" + cursor]
    if not comments or len({c["id"] for c in comments}) != len(comments):
        raise ValueError("Missing or duplicate comments")
    result["comments"] = comments
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 read-thread.py THREAD_ID")
    print(json.dumps(read_thread(sys.argv[1]), ensure_ascii=False))
