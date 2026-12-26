let
    Source = Csv.Document(File.Contents(DataFolder & "/ReturnFact.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"return_id", type text},
        {"line_id", type text},
        {"order_date", type date},
        {"return_date", type date},
        {"sku", type text},
        {"region", type text},
        {"channel", type text},
        {"returned_units", Int64.Type},
        {"resalable", Int64.Type},
        {"reason", type text},
        {"handling_cost_paise", Int64.Type}
    }, "en-US")
in
    Typed
