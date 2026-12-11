import * as React from 'react';
import { createMemoryRouter } from 'react-router-dom';

import { AppLayout, ErrorFallback } from 'components/special';
import { CategoryPage } from 'pages/CategoryPage';
import { HomePage } from 'pages/HomePage';
import { ServicePage } from 'pages/ServicePage';

import { ERoutePath } from './paths';

/**
 * Memory-router: URL в адресной строке / WebView не меняется.
 * Иначе хост Max сбрасывает нативную BackButton после History API.
 */
export const ROUTER = createMemoryRouter(
  [
    {
      path: ERoutePath.root,
      element: <AppLayout />,
      errorElement: <ErrorFallback />,
      children: [
        {
          children: [
            {
              index: true,
              element: <HomePage />,
            },
            {
              path: ERoutePath.categories,
              element: <CategoryPage />,
            },
            {
              path: ERoutePath.category,
              element: <CategoryPage />,
            },
            {
              path: ERoutePath.service,
              element: <ServicePage />,
            },
          ],
        },
      ],
    },
  ],
  {
    initialEntries: [ERoutePath.root],
    initialIndex: 0,
  }
);
