// Page provisoire de l'étape 1. Les textes passeront par next-intl (fr + ar) à l'étape 10.
export default function Home() {
  return (
    <main className="mx-auto flex min-h-full w-full max-w-2xl flex-1 flex-col justify-center gap-4 px-6 py-16">
      <h1 className="text-[28px] font-semibold tracking-tight">find_me</h1>
      <p className="text-base text-neutral-600 dark:text-neutral-400">
        Vos invités retrouvent leurs photos avec un selfie.
      </p>
    </main>
  );
}
