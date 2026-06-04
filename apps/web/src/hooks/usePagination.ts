"use client";

import { useState } from "react";

export function usePagination(initialPage = 0, initialRowsPerPage = 10) {
  const [page, setPage] = useState(initialPage);
  const [rowsPerPage, setRowsPerPage] = useState(initialRowsPerPage);

  return {
    page,
    rowsPerPage,
    setPage,
    setRowsPerPage
  };
}
