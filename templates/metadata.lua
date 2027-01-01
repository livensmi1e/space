function Meta(meta)
    local stringify = pandoc.utils.stringify
    local tags = pandoc.List()
    if meta.tags then
        local values = pandoc.utils.type(meta.tags) == "List" and meta.tags or {meta.tags}
        for _, tag in ipairs(values) do
            tags:insert(stringify(tag))
        end
    end

    local file = assert(io.open(PANDOC_STATE.output_file .. ".json", "w"))
    assert(file:write(pandoc.json.encode({
        title = stringify(meta.title or ""),
        date = stringify(meta.date or ""),
        time = stringify(meta.time or ""),
        description = stringify(meta.description or ""),
        tags = tags,
        draft = meta.isDraft == true,
    })))
    assert(file:close())
end
