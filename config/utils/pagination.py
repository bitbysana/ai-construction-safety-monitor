from django.core.paginator import Paginator


def paginate(queryset, page_number, per_page):
    paginator = Paginator(queryset, per_page)
    page = paginator.get_page(page_number)

    meta = {
        "total": paginator.count,
        "page": page.number,
        "total_pages": paginator.num_pages if paginator.count else 0,
    }
    return page.object_list, meta
