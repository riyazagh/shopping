import { useLoaderData } from "@remix-run/react";
import { BlockStack, Button, Page } from "@shopify/polaris";
import { authenticate } from "../shopify.server";

export const loader = async ({ request }) => {
  const { session } = await authenticate.admin(request);
  const SHOPIFY_API_KEY = process.env.SHOPIFY_API_KEY;
  return { session, SHOPIFY_API_KEY };
};

export default function Index() {
  const { session, SHOPIFY_API_KEY } = useLoaderData();
  const themeEditorUrl = `https://${session.shop}/admin/themes/current/editor?context=apps&template=product&activateAppId=${SHOPIFY_API_KEY}/agent`;

  return (
    <Page>
      <BlockStack gap="500">
        <Button url={themeEditorUrl} target="_blank" external>
          Add Syntra AI Here
        </Button>
      </BlockStack>
    </Page>
  );
}
