import { readFile } from "fs/promises";
import path from "path";
import { notFound } from "next/navigation";
import { getRequestConfig } from "next-intl/server";
import { isValidLocale, routing } from "@/i18n/routing";

export default getRequestConfig(async ({ requestLocale }) => {
  const locale = (await requestLocale) ?? routing.defaultLocale;

  if (!isValidLocale(locale)) {
    notFound();
  }

  const filePath = path.join(process.cwd(), "src", "messages", `${locale}.json`);
  const content = await readFile(filePath, "utf-8");
  const messages = JSON.parse(content);

  return {
    locale,
    messages,
  };
});
