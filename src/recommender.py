"""Item-based collaborative filtering (cosine similarity on the CustomerID x Description matrix)."""
from __future__ import annotations

import difflib

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.preprocessing import normalize


class ItemRecommender:
    """Stores the customer-item matrix sparsely and computes similarity on demand."""

    def __init__(self, df: pd.DataFrame, min_customers: int = 5):
        pivot = df.groupby(["CustomerID", "Description"])["Quantity"].sum().reset_index()
        # keep only products bought by >= min_customers customers (removes noisy one-offs)
        counts = pivot["Description"].value_counts()
        pivot = pivot[pivot["Description"].isin(counts[counts >= min_customers].index)]
        cust = pivot["CustomerID"].astype("category")
        prod = pivot["Description"].astype("category")
        # binary purchase signal (bought / not bought) is robust to bulk-order outliers
        mat = sparse.csr_matrix((np.ones(len(pivot), dtype=np.float32),
                                 (prod.cat.codes, cust.cat.codes)),
                                shape=(len(prod.cat.categories), len(cust.cat.categories)))
        self.products: list[str] = list(prod.cat.categories)
        self.index = {p: i for i, p in enumerate(self.products)}
        self.item_user = mat                       # items x customers
        self.item_user_norm = normalize(mat)       # row L2-normalised -> dot product == cosine
        self.popularity = np.asarray(mat.sum(axis=1)).ravel().astype(int)

    # ------------------------------------------------------------------ lookup
    def resolve(self, query: str) -> str | None:
        """Exact -> substring -> fuzzy match of free text to a product name."""
        q = query.strip().upper()
        if not q:
            return None
        if q in self.index:
            return q
        subs = [p for p in self.products if q in p]
        if subs:
            return max(subs, key=lambda p: self.popularity[self.index[p]])
        close = difflib.get_close_matches(q, self.products, n=1, cutoff=0.6)
        return close[0] if close else None

    def suggest(self, query: str, n: int = 6) -> list[str]:
        q = query.strip().upper()
        if not q:
            return []
        subs = sorted((p for p in self.products if q in p),
                      key=lambda p: -self.popularity[self.index[p]])
        if len(subs) < n:
            subs += [p for p in difflib.get_close_matches(q, self.products, n=n, cutoff=0.5) if p not in subs]
        return subs[:n]

    # ------------------------------------------------------------------ similarity
    def similar(self, product: str, n: int = 5) -> pd.DataFrame:
        i = self.index[product]
        sims = (self.item_user_norm @ self.item_user_norm[i].T).toarray().ravel()
        sims[i] = -1
        top = np.argsort(-sims)[:n]
        return pd.DataFrame({"Product": [self.products[j] for j in top],
                             "Similarity": sims[top],
                             "Buyers": self.popularity[top]})

    def similarity_matrix(self, products: list[str]) -> pd.DataFrame:
        idx = [self.index[p] for p in products]
        sub = self.item_user_norm[idx]
        return pd.DataFrame((sub @ sub.T).toarray(), index=products, columns=products)

    def top_products(self, n: int = 12) -> list[str]:
        return [self.products[i] for i in np.argsort(-self.popularity)[:n]]
