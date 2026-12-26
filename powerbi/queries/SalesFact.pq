let
    Source = Csv.Document(File.Contents(DataFolder & "/SalesFact.csv"), [Delimiter=",", Columns=21, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"line_id", type text},
        {"order_id", type text},
        {"order_date", type date},
        {"month", type text},
        {"region", type text},
        {"channel", type text},
        {"category", type text},
        {"sku", type text},
        {"product_name", type text},
        {"units", Int64.Type},
        {"returned_units", Int64.Type},
        {"gross_sales_paise", Int64.Type},
        {"discount_paise", Int64.Type},
        {"refund_paise", Int64.Type},
        {"cogs_paise", Int64.Type},
        {"fees_paise", Int64.Type},
        {"fulfillment_paise", Int64.Type},
        {"return_handling_paise", Int64.Type},
        {"net_sales_paise", Int64.Type},
        {"gross_profit_paise", Int64.Type},
        {"contribution_paise", Int64.Type}
    }, "en-US")
in
    Typed
