<template>
    <div class="pagination-container py-3">
        <page-title :title="title" class="mx-5">
            <slot name="append-title"/>
            <div style="flex-grow: 1"/>
            <v-text-field
                v-model="searchText"
                label="Search"
                prepend-inner-icon="mdi-magnify"
                class="mr-3 filter-component"
                clearable
            />
            <v-select
                v-model="selectedOrderingIndex"
                :items="orderingSelectItems"
                label="Sort by"
                persistent-hint
                class="mr-3 filter-component"
            />
            <v-tooltip bottom>
                <template v-slot:activator="{ on, attrs }">
                    <v-btn
                        icon
                        @click="reversedOrder = !reversedOrder"
                        v-on="on"
                        v-bind="attrs"
                    >
                        <v-icon>
                            {{reversedOrder ? "mdi-sort-descending" : "mdi-sort-ascending"}}
                        </v-icon>
                    </v-btn>
                </template>
                <span>
                    {{ reversedOrder ? "Ascending" : "Descending" }}
                </span>
            </v-tooltip>
        </page-title>
        <div class="pagination-content py-3">
            <v-row class="d-flex mx-2">
                <v-col
                    class="shrink align-center"
                    v-for="(item, index) in currentItems"
                    :key="startIndex + index"
                    xl="3"
                    lg="4"
                    md="6"
                    sm="12"
                    cols="12"
                >
                    <slot :item="item"/>
                </v-col>
            </v-row>
        </div>
        <v-row class="d-flex align-center justify-center mt-3 pagination-controls">
            <v-pagination
                v-model="internalPage"
                :length="paginationLength"
                :total-visible="6"
            ></v-pagination>
            <v-select
                v-model="pageSizeProp"
                :items="pageSizes"
                item-text="key"
                item-value="value"
                label="Items per Page"
                style="flex: 0 1 100px"
            ></v-select>
        </v-row>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop, PropSync, Watch } from "vue-property-decorator";
import PageTitle from "./PageTitle.vue";

/**
 * Pagination control to paginate different items
 * Has a slot which can be used to display the item.
 */
@Component({
    name: "Pagination",
    components: {
        PageTitle
    }
})
export default class Pagination extends Vue {

    /**
     * Title of the Page
     */
    @Prop({default: "", type: String})
    title!: string

    /**
     * All items which are displayed
     */
    @Prop({ default: () => [] })
    private items!: any[];

    /**
     * Function to transform an element to a string for filter
     */
    @Prop()
    private stringify!: (element: any) => string;

    /**
     * Order functions with name
     */
    @Prop()
    private orderings!: {name: string, order: (elements: any[]) => any[]}[]

    @PropSync("pageSize")
    private pageSizeProp!: number;

    /**
     * Items for the v-select 
     */
    private get orderingSelectItems(): {text: string, value: number}[] {
        return this.orderings.map((ordering, index) => ({
            text: ordering.name,
            value: index
        }));
    }

    /**
     * Text of the search textfield
     */
    private searchText = "";

    /**
     * If true, the order is reversed
     */
    private reversedOrder = false;

    /**
     * Current selected order function
     */
    private selectedOrderingIndex = 0;

    private get sortedFilteredItems(): any[] {
        const order = this.orderings[this.selectedOrderingIndex].order;
        const orderedItems = order(this.items.filter(item => this.stringify(item).includes(this.searchText ?? "")));
        if (this.reversedOrder) {
            orderedItems.reverse();
        }
        return orderedItems;
    }

    /**
     * Possible Page sizes
     */
    private readonly pageSizes: PageSize[] = [
        { key: "5", value: 5 },
        { key: "10", value: 10 },
        { key: "15", value: 15 },
        { key: "20", value: 20 },
        { key: "25", value: 25 },
        { key: "All", value: Number.MAX_SAFE_INTEGER },
    ];

    /**
     * The internal current page index, indexed from 1
     */
    private internalPage = 1;

    /**
     * Getter for the page, indexed from 0
     */
    private get page(): number {
        return this.internalPage -1;
    }

    /**
     * Setter for the page, indexed from 0
     */
    private set page(value: number) {
        this.internalPage = value + 1;
    }

    /**
     * The current page count
     */
    private get paginationLength(): number {
        return Math.ceil(this.sortedFilteredItems.length / this.pageSizeProp);
    }

    /**
     * The first index displayed
     */
    private get startIndex(): number {
        return this.page * this.pageSizeProp;
    }

    /**
     * Gets the items on the current page
     */
    private get currentItems(): any[] {
        return this.sortedFilteredItems.slice(this.startIndex, this.startIndex + this.pageSizeProp);
    }

    /**
     * If the amount of items per page is changed, the page size needs to be adapted.
     * Updates the page, so that the current first item will still be displayed
     */
    @Watch("pageSizeProp")
    private handlePageSizeChanged(newSize: number, oldSize: number): void {
        const currentFirstItem = this.page * oldSize;
        this.page = Math.floor(currentFirstItem / newSize);
    }

    /**
     * Watches pagination length and ensures that the page is always in bounds
     */
    @Watch("paginationLength")
    private handlePaginationLengthChanged(): void {
        this.page = Math.max(0, Math.min(this.page, this.paginationLength - 1));
    }
}

/**
 * Defines a PageSize
 */
interface PageSize {
    key: string;
    value: number;
}
</script>
<style scoped>
.filter-component {
    max-width: 300px;
}
.pagination-container {
    height: calc(100vh - 64px);
    max-width: 100%;
    display: flex;
    flex-direction: column;
}
.pagination-content {    
    overflow: auto;
    flex-basis: auto;
}
.pagination-controls {
    flex-grow: 0;
}
</style>
