import type { Metadata } from 'next';
import './globals.css';
import PageShell from '@/components/layout/PageShell';
import Providers from '@/components/Providers';

export const metadata: Metadata = {
  title: 'Archival — Ask My Docs',
  description: 'Premium document intelligence powered by RAG',
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="font-body">
        <Providers>
          <PageShell>{children}</PageShell>
        </Providers>
      </body>
    </html>
  );
}
